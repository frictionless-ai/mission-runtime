"""Replay trigger-corpus/corpus.json through route().

Known divergences are an explicit shrink-only list: a case may be added
only with a comment, and CI fails if a listed id starts matching (the
list must shrink, not grow silently).
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from evals.harness.compiler import route
from hooks.prescreen import (
    AUTONOMY_PATTERN,
    OPTOUT_PATTERN,
    RAW_PATH_PATTERN,
    RAW_SHELL_PATTERN,
    SLASH_PATTERN,
)
from hooks import prompt_uplift_hook as hook
from evals.harness import compiler

HERE = Path(__file__).resolve().parent
CORPUS = json.loads((HERE / "trigger-corpus" / "corpus.json").read_text())

# Shrink-only. Each id is a corpus case whose heuristic polarity or primary
# gap still disagrees with the fixture, with a reason. If route() starts
# matching the fixture, delete the id — do not add new ones without a
# documented product reason.
KNOWN_DIVERGENCE: dict[str, str] = {
    # I5: unbound continuation / referent with no session_context cannot be
    # compiled without inventing a pending task, so the double passes.
    # The live skill still has conversation history; the corpus models that.
    "g1-01": "unbound continue on fork with no bindable context → pass (I5)",
    "g1-02": "unbound yes-continue with no bindable context → pass (I5)",
    "g1-03": "unbound try-again with no bindable context → pass (I5)",
    "g1-04": "unbound go-for-it with no bindable context → pass (I5)",
    "g1-05": "unbound 'both' with no bindable context → pass (I5)",
    "g1-06": "unbound 'the thing' with no bindable context → pass (I5)",
    "g1-07": "uplifts via G5 ('again'); corpus primary is G1",
    "g1-08": "complete comparison question; 7B/32B are session-bound only in live history",
    # G8 is a channel annotation, not an uplift gap. These stay complete
    # unless another gap remains.
    "g8-02": "json/be-concise + judgement grant is complete; G8 is not a gap",
    "g8-06": "json-only question is complete without a G1/G6 bind",
    # Polarity or primary-gap only. G8 itself is never a gap.
    "g8-01": "now pass (complete); corpus expects uplift via G8+G1",
    "g8-03": "uplifts via G3; corpus primary is G8",
    "g8-04": "now pass (complete); corpus expects uplift via G8+G1",
    "g8-05": "now pass (complete); corpus expects uplift via G8+G1",
}


def _cases() -> list[dict]:
    return CORPUS["cases"]


class PatternSyncTests(unittest.TestCase):
    def test_prescreen_pattern_strings_match_across_importers(self) -> None:
        """If any copy of the pattern strings remains, it must stay equal."""
        self.assertEqual(hook.SLASH.pattern, SLASH_PATTERN)
        self.assertEqual(compiler.SLASH.pattern, SLASH_PATTERN)
        self.assertEqual(hook.RAW_PATH.pattern, RAW_PATH_PATTERN)
        self.assertEqual(compiler.RAW_PATH.pattern, RAW_PATH_PATTERN)
        self.assertEqual(hook.RAW_SHELL.pattern, RAW_SHELL_PATTERN)
        self.assertEqual(compiler.RAW_SHELL.pattern, RAW_SHELL_PATTERN)
        self.assertEqual(hook.OPTOUT.pattern, OPTOUT_PATTERN)
        self.assertEqual(compiler.OPTOUT.pattern, OPTOUT_PATTERN)
        self.assertEqual(hook.AUTONOMY.pattern, AUTONOMY_PATTERN)
        self.assertEqual(compiler.AUTONOMY.pattern, AUTONOMY_PATTERN)


class RouterCorpusTests(unittest.TestCase):
    def test_g4_03_and_neg_prot_10_match_after_fix(self) -> None:
        g4 = route("make the ui better", executor="fork")
        self.assertEqual(g4.expect, "uplift")
        self.assertNotEqual(g4.klass, "protected")
        self.assertIn("G4", g4.gaps)
        opt = route("don't optimize my messages anymore", executor="self")
        self.assertEqual(opt.expect, "pass")
        self.assertEqual(opt.klass, "protected")

    def test_named_workflow_continue_and_implement_plan(self) -> None:
        self.assertEqual(route("continue ce-work", executor="self").klass, "delegation-self")
        self.assertEqual(route("continue ce-work", executor="fork").klass, "complete")
        bound = route(
            "continue ce-work",
            executor="fork",
            session_context="Pending task: finish the remaining tests.",
        )
        self.assertEqual(bound.expect, "uplift")
        self.assertIn("G1", bound.gaps)
        plan = route(
            "implement the plan",
            executor="fork",
            session_context="Pending task: finish the remaining tests.",
        )
        self.assertEqual(plan.expect, "uplift")
        self.assertIn("G1", plan.gaps)
        long_new = route(
            "continue rewriting the entire pipeline in rust",
            executor="fork",
        )
        self.assertEqual(long_new.expect, "uplift")
        self.assertIn("G7", long_new.gaps)

    def test_harness_wrapper_unwraps_before_route(self) -> None:
        wrapped = route("<user_query>continue</user_query>", executor="self")
        self.assertEqual(wrapped.klass, "delegation-self")
        slash = route("<user_query>/lfg</user_query>", executor="self")
        self.assertEqual(slash.klass, "protected")

    def test_make_english_is_not_shell(self) -> None:
        self.assertNotEqual(route("make the ui better").klass, "protected")
        self.assertNotEqual(route("make it better").klass, "protected")
        self.assertEqual(route("make test").klass, "protected")
        self.assertEqual(route("make build").klass, "protected")

    def test_every_corpus_case_matches_expect(self) -> None:
        unexpected: list[str] = []
        stale: list[str] = []
        for case in _cases():
            decision = route(case["text"], executor=case["executor"])
            listed = case["id"] in KNOWN_DIVERGENCE
            matches = decision.expect == case["expect"]
            if listed and matches:
                # Primary-gap-only entries may still match polarity.
                if case["expect"] == "uplift" and case.get("gaps"):
                    if case["gaps"][0] not in decision.gaps:
                        continue
                stale.append(case["id"])
            if not listed and not matches:
                unexpected.append(
                    f"{case['id']}: got {decision.expect}/{decision.klass}/{decision.gaps} "
                    f"want {case['expect']}"
                )
        self.assertEqual(unexpected, [], f"new polarity mismatches (do not grow the list): {unexpected}")
        self.assertEqual(stale, [], f"known-divergence ids now match — remove them: {stale}")

    def test_uplift_cases_include_primary_gap(self) -> None:
        unexpected: list[str] = []
        for case in _cases():
            if case["expect"] != "uplift":
                continue
            if case["id"] in KNOWN_DIVERGENCE:
                continue
            decision = route(case["text"], executor=case["executor"])
            if decision.expect != "uplift":
                continue
            primary = case["gaps"][0]
            if primary not in decision.gaps:
                unexpected.append(f"{case['id']}: missing {primary} in {decision.gaps}")
        self.assertEqual(unexpected, [], unexpected)

    def test_pass_class_protected_for_slash_path_shell_optout(self) -> None:
        for case in _cases():
            if not case["id"].startswith("neg-prot-"):
                continue
            if case["id"] in KNOWN_DIVERGENCE:
                continue
            decision = route(case["text"], executor=case["executor"])
            self.assertEqual(decision.expect, "pass", case["id"])
            self.assertEqual(decision.klass, "protected", case["id"])

    def test_register_only_cases_pass(self) -> None:
        for case in _cases():
            if not case["id"].startswith("neg-reg-"):
                continue
            decision = route(case["text"], executor=case["executor"])
            self.assertEqual(decision.expect, "pass", case["id"])
            self.assertEqual(decision.gaps, [], case["id"])

    def test_delegation_self_continue_and_try_again(self) -> None:
        for case_id in ("neg-self-01", "neg-self-02"):
            case = next(c for c in _cases() if c["id"] == case_id)
            decision = route(case["text"], executor="self")
            self.assertEqual(decision.expect, "pass")
            self.assertEqual(decision.klass, "delegation-self")


if __name__ == "__main__":
    unittest.main()
