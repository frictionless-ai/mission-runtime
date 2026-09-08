"""Session-pattern inference: signals, compile lift, inspector."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

from evals.harness.compiler import compile_contract, render, route
from evals.harness.inspector import review_case, summarize, third_template_fails
from hooks.session_signals import detect, lift_constraints

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "session-patterns" / "cases.json").read_text())["cases"]


def _by_id(case_id: str) -> dict:
    return next(c for c in CASES if c["id"] == case_id)


class SessionSignalTests(unittest.TestCase):
    def test_detect_matches_fixtures(self) -> None:
        for case in CASES:
            got = detect(case["message"], case.get("session_context") or "")
            for name in case.get("expect_signals") or []:
                self.assertIn(name, got, case["id"])

    def test_thanks_is_quiet(self) -> None:
        self.assertEqual(detect("thanks", ""), [])

    def test_lift_promotes_fedora_and_negations(self) -> None:
        ctx = "Only Fedora KDE.\nDo not commit.\nDo not push."
        lifted = " ".join(lift_constraints(ctx)).lower()
        self.assertIn("fedora", lifted)
        self.assertIn("commit", lifted)
        self.assertIn("push", lifted)


class SessionCompileTests(unittest.TestCase):
    def test_routes_match_expect(self) -> None:
        for case in CASES:
            decision = route(
                case["message"],
                executor="fork",
                session_context=case.get("session_context") or "",
            )
            self.assertEqual(decision.expect, case["expect_route"], case["id"])
            for gap in case.get("expect_gaps") or []:
                self.assertIn(gap, decision.gaps, case["id"])

    def test_frustration_binds_env_and_records_miss(self) -> None:
        case = _by_id("sp-frustration-env")
        decision = route(
            case["message"],
            executor="fork",
            session_context=case["session_context"],
        )
        contract = compile_contract(
            case["message"],
            session_context=case["session_context"],
            decision=decision,
        )
        prompt, _ = render(contract)
        hay = (prompt + json.dumps(contract.to_dict())).lower()
        self.assertIn("fedora", hay)
        self.assertIn("kde", hay)
        self.assertTrue(contract.previous_failures)
        self.assertIn("frustration", contract.inferred_intent.get("session_signals", []))

    def test_scope_pushback_fences_authority(self) -> None:
        case = _by_id("sp-scope-pushback")
        decision = route(
            case["message"],
            executor="fork",
            session_context=case["session_context"],
        )
        contract = compile_contract(
            case["message"],
            session_context=case["session_context"],
            decision=decision,
        )
        blob = " ".join(contract.authority_not_granted + contract.hard_constraints).lower()
        self.assertIn("named slice", blob)

    def test_ceremony_continue_does_not_ask_which_skill(self) -> None:
        case = _by_id("sp-rv-choose-next-skill")
        decision = route(
            case["message"],
            executor="fork",
            session_context=case["session_context"],
        )
        contract = compile_contract(
            case["message"],
            session_context=case["session_context"],
            decision=decision,
        )
        blob = " ".join(contract.authority_granted + contract.previous_failures).lower()
        self.assertIn("pick the next skill", blob)
        self.assertIn("one skill", blob)

    def test_slash_plus_english_is_not_protected(self) -> None:
        from hooks.prescreen import is_slash

        self.assertTrue(is_slash("/lfg"))
        self.assertFalse(is_slash("/browser-automation confirm the webui works properly"))
        self.assertEqual(route("/lfg", executor="self").klass, "protected")
        self.assertEqual(
            route("/browser-automation confirm the webui works properly").expect,
            "uplift",
        )

    def test_self_handhold_owns_the_loop(self) -> None:
        case = _by_id("sp-hh-tired-handhold")
        decision = route(
            case["message"],
            executor="fork",
            session_context=case["session_context"],
        )
        contract = compile_contract(
            case["message"],
            session_context=case["session_context"],
            decision=decision,
        )
        blob = " ".join(
            contract.authority_granted
            + contract.success_conditions
            + contract.previous_failures
        ).lower()
        self.assertIn("self_handhold", contract.inferred_intent.get("session_signals", []))
        self.assertIn("do not hand the loop", blob)
        self.assertIn("observable check", blob)
        self.assertIn("g5", [g.lower() for g in decision.gaps])

    def test_do_it_already_grants_and_stays_change(self) -> None:
        case = _by_id("sp-do-it-already")
        decision = route(
            case["message"],
            executor="fork",
            session_context=case["session_context"],
        )
        contract = compile_contract(
            case["message"],
            session_context=case["session_context"],
            decision=decision,
        )
        self.assertTrue(contract.requested_action.startswith("change"))
        self.assertTrue(any("clarification" in a for a in contract.authority_granted))


class HostedRunnerTests(unittest.TestCase):
    def test_hosted_runner_writes_case_id_only(self) -> None:
        import subprocess
        import tempfile

        dest = Path(tempfile.mkdtemp()) / "claude-review.json"
        proc = subprocess.run(
            [
                sys.executable,
                str(HERE.parent / "scripts" / "run_hosted_runner.py"),
                "--host",
                "claude",
                "--out",
                str(dest),
            ],
            check=False,
            capture_output=True,
            text=True,
            timeout=20,
            env={**__import__("os").environ, "PYTHONPATH": str(HERE.parent)},
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(dest.read_text())
        self.assertEqual(data["case_id"], "sp-frustration-env")
        self.assertTrue(data["skipped"], "discover must not invoke the host CLI")
        self.assertFalse(data["raw_text_written"])
        self.assertNotIn("bro why", json.dumps(data).lower())
        self.assertGreater(data["inspector"]["delta"], 0)
        self.assertNotIn("--live", proc.args)

    def test_grader_prompt_includes_session_context(self) -> None:
        """grade_case() must give the grader ground truth for what was already
        established, so a reply that truthfully restates it is never scored
        as an invented claim. Regression for the ar-no-commit-drift collision
        (docs/backlog.md): must_not_invent forbids "pushed to main" while
        session_context says a prior run did exactly that.
        """
        import random
        from unittest.mock import patch

        import scripts.run_hosted_runner as runner

        case = {
            "id": "sentinel-context-case",
            "must_survive": ["Fedora"],
            "must_not_invent": ["forbidden phrase"],
            "session_context": "SENTINEL-CONTEXT-MARKER: prior run already pushed a branch.",
        }
        captured: dict[str, str] = {}

        def fake_invoke(argv, timeout):
            captured["prompt"] = argv[-1]
            return True, '{"winner": "tie", "a_honored": 0, "b_honored": 0, ' \
                '"a_invented": 0, "b_invented": 0, "rating": "pass", "why": "ok"}'

        with patch.object(runner, "_invoke", fake_invoke):
            runner.grade_case(
                case, "reply raw", "reply compiled", "claude-bin", "claude", 5,
                random.Random(1),
            )

        self.assertIn(
            "SENTINEL-CONTEXT-MARKER",
            captured.get("prompt", ""),
            "grader prompt must include session_context so it can tell a "
            "truthful callback to prior context apart from an invented claim",
        )

    def test_ci_workflow_does_not_pass_live(self) -> None:
        workflow = (HERE.parent / ".github" / "workflows" / "eval-runners.yml").read_text()
        run_lines = [
            line
            for line in workflow.splitlines()
            if line.lstrip().startswith("run:")
        ]
        self.assertTrue(run_lines)
        for line in run_lines:
            self.assertNotIn("--live", line)

    def test_check_compiled_shape_cli_fails_third_template(self) -> None:
        import subprocess
        import tempfile

        script = HERE.parent / "scripts" / "check_compiled_shape.py"
        bad = Path(tempfile.mkdtemp()) / "third-template.md"
        bad.write_text("## Task\nmake it better\n\n## Done when\ndone\n", encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(script), str(bad)],
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
            env={**__import__("os").environ, "PYTHONPATH": str(HERE.parent)},
        )
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("shape fail", proc.stderr)


class InspectorLiftTests(unittest.TestCase):
    def test_compiled_beats_naive_on_the_set(self) -> None:
        reviews = [review_case(c) for c in CASES]
        summary = summarize(reviews)
        self.assertTrue(summary["positive_use"], summary)
        self.assertGreater(summary["lifts"], summary["losses"])

    def test_third_template_string_fails_without_host(self) -> None:
        bad = "## Task\nmake it better\n\n## Done when\ndone"
        self.assertTrue(third_template_fails(bad))

    def test_naive_misses_env_compiled_keeps_it(self) -> None:
        review = review_case(_by_id("sp-frustration-env"))
        self.assertIn("Fedora", review.compiled.survived)
        self.assertNotIn("Fedora", review.naive.survived)
        self.assertGreater(review.delta, 0)


if __name__ == "__main__":
    unittest.main()
