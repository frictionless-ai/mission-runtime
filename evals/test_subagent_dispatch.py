"""Assert the compiler calls the right subagents with the right payloads.

Run from the repo root:

    python3 -m unittest evals.test_subagent_dispatch -v
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from evals.harness.compiler import route
from evals.harness.dispatch import EXECUTOR, PROMPT_ENGINEER, run_uplift
from evals.harness.hook_client import hook_marked, run_hook

HERE = Path(__file__).resolve().parent
PAIRS = json.loads((HERE / "reddit-pairs" / "pairs.json").read_text())

ENGINEER_KEYS = {"execution_contract", "target_model"}
EXECUTOR_KEYS = {"compiled_prompt", "execution_hints"}
FAMILY_TOKENS = (
    "claude-fable",
    "claude-opus",
    "claude-sonnet",
    "gpt-5",
    "gemini",
    "deepseek",
    "portable-base",
    "adapter",
    "reasoning.effort",
    "text.verbosity",
)


def _pairs() -> list[dict]:
    return PAIRS["pairs"]


def _short() -> list[dict]:
    return [p for p in _pairs() if p.get("short_lazy")]


def _walk_strings(obj) -> list[str]:
    out: list[str] = []
    if isinstance(obj, dict):
        for value in obj.values():
            out.extend(_walk_strings(value))
    elif isinstance(obj, list):
        for value in obj:
            out.extend(_walk_strings(value))
    elif isinstance(obj, str):
        out.append(obj)
    return out


class HookIsolationTests(unittest.TestCase):
    def test_marks_lazy_reddit_message(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = run_hook(
                "gen 10 tiktok video ideas for music artists",
                session_id="hook-lazy",
                state_dir=tmp,
            )
        self.assertTrue(hook_marked(result))

    def test_silent_on_slash_and_shell(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(run_hook("/help", session_id="h1", state_dir=tmp))
            self.assertIsNone(run_hook("git status", session_id="h2", state_dir=tmp))
            self.assertIsNone(run_hook("make test", session_id="h3", state_dir=tmp))

    def test_silent_in_subagent_session(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = run_hook(
                "continue",
                session_id="sub",
                extra={"agent_type": "prompt-engineer"},
                state_dir=tmp,
            )
        self.assertIsNone(result)


class DelegationBoundaryTests(unittest.TestCase):
    def test_continue_on_self_does_not_dispatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            trace = run_uplift("continue", executor="self", state_dir=tmp)
        self.assertEqual(trace.route_expect, "pass")
        self.assertEqual(trace.agents(), [])

    def test_continue_on_fork_with_context_dispatches_isolated_contract(self) -> None:
        ctx = "Pending task: finish the remaining tests in evals/test_subagent_dispatch.py"
        with tempfile.TemporaryDirectory() as tmp:
            trace = run_uplift(
                "continue",
                session_context=ctx,
                executor="fork",
                target_model="claude-fable-5",
                state_dir=tmp,
            )
        self.assertEqual(trace.route_expect, "uplift")
        self.assertEqual(trace.agents(), [PROMPT_ENGINEER, EXECUTOR])
        engineer = trace.payload_for(PROMPT_ENGINEER)
        assert engineer is not None
        self.assertTrue(set(engineer) <= ENGINEER_KEYS)
        self.assertIn("execution_contract", engineer)
        self.assertEqual(engineer["target_model"], "claude-fable-5")
        contract = engineer["execution_contract"]
        self.assertTrue(contract["objective"])
        self.assertTrue(contract["relevant_context"])
        blob = json.dumps(engineer).lower()
        self.assertNotIn("user_message", blob)
        self.assertNotIn("conversation", blob)
        executor = trace.payload_for(EXECUTOR)
        assert executor is not None
        self.assertEqual(set(executor), EXECUTOR_KEYS)
        self.assertIn(ctx.split()[0], executor["compiled_prompt"])

    def test_tell_me_how_stays_answer_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            trace = run_uplift(
                "tell me how you'd migrate this to postgres. don't modify anything.",
                session_context="Project is on sqlite.",
                executor="fork",
                state_dir=tmp,
            )
        assert trace.contract is not None
        self.assertTrue(trace.contract.requested_action.startswith("answer"))
        self.assertIn("don't modify anything", trace.contract.authority_not_granted)
        self.assertIn("[authority_not_granted]", trace.compiled_prompt)

    def test_omitted_target_does_not_infer_or_describe_models(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            trace = run_uplift(
                "continue",
                session_context="Pending task: finish the remaining tests.",
                executor="fork",
                state_dir=tmp,
            )
        engineer = trace.payload_for(PROMPT_ENGINEER)
        assert engineer is not None
        self.assertNotIn("target_model", engineer)
        self.assertNotIn("target_model", trace.execution_hints)
        self.assertNotIn("effort", trace.execution_hints)
        self.assertNotIn("verbosity", trace.execution_hints)
        blob = (
            json.dumps(engineer)
            + json.dumps(trace.execution_hints)
            + trace.compiled_prompt
        ).lower()
        for token in FAMILY_TOKENS:
            self.assertNotIn(token, blob, token)

    def test_engineer_payload_keyset(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            named = run_uplift(
                "continue",
                session_context="Pending task: finish the remaining tests.",
                executor="fork",
                target_model="claude-fable-5",
                state_dir=tmp,
            )
            omitted = run_uplift(
                "continue",
                session_context="Pending task: finish the remaining tests.",
                executor="fork",
                state_dir=tmp,
            )
        engineer = named.payload_for(PROMPT_ENGINEER)
        assert engineer is not None
        self.assertTrue(set(engineer) <= ENGINEER_KEYS)
        self.assertEqual(engineer["target_model"], "claude-fable-5")
        omitted_eng = omitted.payload_for(PROMPT_ENGINEER)
        assert omitted_eng is not None
        self.assertEqual(set(omitted_eng), {"execution_contract"})

    def test_executor_payload_keyset_and_no_raw_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            trace = run_uplift(
                "make it better",
                session_context="Referent: a draft outreach email sitting in the previous turn.",
                executor="fork",
                state_dir=tmp,
            )
        executor = trace.payload_for(EXECUTOR)
        assert executor is not None
        self.assertEqual(set(executor), EXECUTOR_KEYS)
        self.assertNotIn("user_message", executor)
        self.assertNotIn("conversation", executor)
        self.assertNotIn("lazy_message", executor)
        self.assertNotEqual(executor["compiled_prompt"].strip(), "make it better")

    def test_explicit_target_does_not_mention_other_families(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fable = run_uplift(
                "continue",
                session_context="Pending task: finish the remaining tests.",
                executor="fork",
                target_model="claude-fable-5",
                state_dir=tmp,
            )
            sol = run_uplift(
                "continue",
                session_context="Pending task: finish the remaining tests.",
                executor="fork",
                target_model="gpt-5.6-sol",
                state_dir=tmp,
            )
        self.assertEqual(fable.execution_hints.get("effort"), "high")
        fable_blob = (json.dumps(fable.execution_hints) + fable.compiled_prompt).lower()
        for token in ("gpt-5", "gemini", "deepseek", "claude-opus", "portable-base", "adapters.md"):
            self.assertNotIn(token, fable_blob, token)
        self.assertEqual(sol.execution_hints.get("effort"), "medium")
        self.assertEqual(sol.execution_hints.get("verbosity"), "medium")
        sol_blob = (json.dumps(sol.execution_hints) + sol.compiled_prompt).lower()
        for token in ("claude-fable", "claude-opus", "gemini", "deepseek"):
            self.assertNotIn(token, sol_blob, token)

    def test_unknown_target_is_portable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            trace = run_uplift(
                "continue",
                session_context="Pending task: finish the remaining tests.",
                executor="fork",
                target_model="unknown-model-xyz",
                state_dir=tmp,
            )
        self.assertEqual(trace.execution_hints.get("target_model"), "unknown-model-xyz")
        self.assertNotIn("effort", trace.execution_hints)
        self.assertNotIn("verbosity", trace.execution_hints)
        blob = (json.dumps(trace.execution_hints) + trace.compiled_prompt).lower()
        for token in ("claude-fable", "gpt-5", "gemini", "deepseek", "reasoning.effort"):
            self.assertNotIn(token, blob, token)

    def test_empty_and_whitespace_target_treated_as_omitted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            trace = run_uplift(
                "continue",
                session_context="Pending task: finish the remaining tests.",
                executor="fork",
                target_model="   ",
                state_dir=tmp,
            )
        engineer = trace.payload_for(PROMPT_ENGINEER)
        assert engineer is not None
        self.assertNotIn("target_model", engineer)
        self.assertNotIn("effort", trace.execution_hints)
        self.assertNotIn("verbosity", trace.execution_hints)

    def test_unknown_gpt5_prefix_has_no_family_knobs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            trace = run_uplift(
                "continue",
                session_context="Pending task: finish the remaining tests.",
                executor="fork",
                target_model="gpt-5-unknown-snapshot",
                state_dir=tmp,
            )
        self.assertNotIn("effort", trace.execution_hints)
        self.assertNotIn("verbosity", trace.execution_hints)

    def test_continue_fork_without_context_does_not_invent_task(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            trace = run_uplift("continue", executor="fork", state_dir=tmp)
        self.assertEqual(trace.route_expect, "pass")
        self.assertEqual(trace.agents(), [])

    def test_raw_message_absent_from_engineer_values_when_context_binds(self) -> None:
        raw = "make it better"
        ctx = "Referent: a draft outreach email sitting in the previous turn."
        with tempfile.TemporaryDirectory() as tmp:
            trace = run_uplift(raw, session_context=ctx, executor="fork", state_dir=tmp)
        engineer = trace.payload_for(PROMPT_ENGINEER)
        assert engineer is not None
        for value in _walk_strings(engineer):
            self.assertNotEqual(value.strip(), raw)
            self.assertNotIn(raw, value)


class RedditGoldPairTests(unittest.TestCase):
    def test_every_pair_dispatches_isolated_engineer_then_executor(self) -> None:
        for pair in _pairs():
            with self.subTest(pair["id"]):
                with tempfile.TemporaryDirectory() as tmp:
                    trace = run_uplift(
                        pair["lazy_message"],
                        session_context=pair.get("session_context", ""),
                        executor=pair.get("executor", "fork"),
                        state_dir=tmp,
                    )
                if pair.get("short_lazy"):
                    self.assertEqual(trace.route_expect, "uplift", pair["id"])
                if trace.route_expect != "uplift":
                    self.assertEqual(trace.agents(), [])
                    continue
                self.assertEqual(trace.agents(), pair["expect_agents"], pair["id"])
                engineer = trace.payload_for(PROMPT_ENGINEER)
                assert engineer is not None
                self.assertTrue(set(engineer) <= ENGINEER_KEYS)
                self.assertIn("execution_contract", engineer)
                self.assertNotIn("target_model", engineer)
                blob = json.dumps(engineer).lower()
                forbidden = pair.get("forbidden_in_engineer_payload", ["user_message"])
                if "conversation" not in forbidden:
                    forbidden = list(forbidden) + ["conversation"]
                for token in forbidden:
                    self.assertNotIn(token.lower(), blob, pair["id"])
                if pair.get("session_context") and len(pair["lazy_message"]) < 80:
                    raw = pair["lazy_message"]
                    for value in _walk_strings(engineer):
                        self.assertNotEqual(value.strip(), raw, pair["id"])
                        self.assertNotIn(raw, value, pair["id"])
                executor = trace.payload_for(EXECUTOR)
                assert executor is not None
                self.assertEqual(set(executor), EXECUTOR_KEYS)

    def test_compiled_prompt_covers_source_gold_intersection(self) -> None:
        for pair in _pairs():
            with self.subTest(pair["id"]):
                with tempfile.TemporaryDirectory() as tmp:
                    trace = run_uplift(
                        pair["lazy_message"],
                        session_context=pair.get("session_context", ""),
                        executor=pair.get("executor", "fork"),
                        state_dir=tmp,
                    )
                if trace.route_expect != "uplift":
                    continue
                haystack = trace.compiled_prompt.lower()
                missing = [tok for tok in pair["must_preserve"] if tok.lower() not in haystack]
                self.assertEqual(missing, [], f"{pair['id']} missing {missing}")
                if pair.get("action_mode"):
                    assert trace.contract is not None
                    self.assertTrue(
                        trace.contract.requested_action.startswith(pair["action_mode"]),
                        f"{pair['id']} mode {trace.contract.requested_action} != {pair['action_mode']}",
                    )

    def test_optional_gold_improvements_are_not_invented(self) -> None:
        """I1: a commenter's extra must not be invented for any gold pair."""
        for pair in _pairs():
            extras = pair.get("optional_gold_improvements") or []
            if not extras:
                continue
            with self.subTest(pair["id"]):
                with tempfile.TemporaryDirectory() as tmp:
                    trace = run_uplift(
                        pair["lazy_message"],
                        session_context=pair.get("session_context", ""),
                        executor=pair.get("executor", "fork"),
                        state_dir=tmp,
                    )
                haystack = (
                    trace.compiled_prompt
                    + json.dumps(trace.contract.to_dict() if trace.contract else {})
                ).lower()
                leaked = [tok for tok in extras if tok.lower() in haystack]
                self.assertEqual(leaked, [], f"{pair['id']} invented {leaked}")

    def test_comment_sourced_pairs_are_present(self) -> None:
        """At least some gold targets come from in-thread rewrite comments."""
        comment_pairs = [
            p for p in _pairs() if (p.get("source") or {}).get("gold_kind") == "comment"
        ]
        self.assertGreaterEqual(len(comment_pairs), 8)
        urls = {p["source"]["url"] for p in comment_pairs if p.get("source", {}).get("url")}
        self.assertGreaterEqual(len(urls), 6)

    def test_hook_marks_every_short_lazy_pair(self) -> None:
        for pair in _short():
            with self.subTest(pair["id"]):
                with tempfile.TemporaryDirectory() as tmp:
                    result = run_hook(
                        pair["lazy_message"],
                        session_id=f"hook-{pair['id']}",
                        state_dir=tmp,
                    )
                self.assertTrue(hook_marked(result), pair["id"])

    def test_short_lazy_reddit_examples_dispatch(self) -> None:
        self.assertGreaterEqual(len(_short()), 6)
        for pair in _short():
            with self.subTest(pair["id"]):
                with tempfile.TemporaryDirectory() as tmp:
                    trace = run_uplift(
                        pair["lazy_message"],
                        session_context=pair.get("session_context", ""),
                        executor=pair.get("executor", "fork"),
                        state_dir=tmp,
                    )
                self.assertEqual(trace.route_expect, "uplift", pair["id"])
                self.assertEqual(trace.agents(), pair["expect_agents"], pair["id"])
                haystack = trace.compiled_prompt.lower()
                for tok in pair["must_preserve"]:
                    self.assertIn(tok.lower(), haystack, pair["id"])


class RouterSanityTests(unittest.TestCase):
    def test_register_alone_is_not_a_gap(self) -> None:
        decision = route(
            "wtf is dockstarter? what does it do that portainer wouldn't?",
            executor="self",
        )
        self.assertEqual(decision.expect, "pass")
        self.assertEqual(decision.klass, "complete")


if __name__ == "__main__":
    unittest.main()
