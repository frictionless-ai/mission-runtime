"""Constraints stated once in a session must survive into the next contract.

The archive says this is where sessions burn turns: the user states a
constraint, the agent drops it, and the user restates it annoyed several
turns later. These tests pin the carrying behavior and the promise that
nothing is invented on the user's behalf.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from evals.harness.inspector import review_case, summarize
from hooks.constraint_carry import carry, carry_presentation, carry_task, classes
from hooks.session_signals import lift_constraints

_REPO = Path(__file__).resolve().parents[1]
ARCHIVE_CASES = _REPO / "evals" / "session-patterns" / "archive-cases.json"


class TestCarry(unittest.TestCase):
    def test_empty_context_carries_nothing(self):
        self.assertEqual(carry(""), [])
        self.assertEqual(carry("   \n  "), [])

    def test_carries_constraint_stated_mid_sentence(self):
        # The regression this module exists for: lift_constraints was line
        # anchored, so a constraint inside a sentence never survived.
        ctx = "Working on the importer and don't commit anything until I say so."
        self.assertTrue(any("don't commit" in p.lower() for p in carry(ctx)))

    def test_carries_each_mined_class(self):
        ctx = (
            "I'm on Fedora KDE. don't push to the remote. only the one file. "
            "plain english. no placeholders. actually run the tests."
        )
        found = classes(ctx)
        for cls in ("env", "prohibition", "scope", "format", "completeness", "verification"):
            self.assertIn(cls, found, f"{cls} not carried")

    def test_never_returns_text_absent_from_context(self):
        ctx = "I'm on Fedora. don't commit."
        for phrase in carry(ctx):
            self.assertIn(
                phrase.lower().rstrip("."),
                ctx.lower(),
                f"carried phrase not present in context: {phrase!r}",
            )

    def test_longer_statement_wins_over_prefix(self):
        ctx = "don't commit until the tests are green"
        out = [p.lower() for p in carry(ctx)]
        self.assertTrue(any("until the tests" in p for p in out), out)
        self.assertNotIn("don't commit", out)

    def test_trailing_function_words_trimmed(self):
        ctx = "don't commit anything and then run the suite"
        for phrase in carry(ctx):
            self.assertFalse(
                phrase.lower().split()[-1] in {"and", "then", "so", "the"},
                f"untrimmed tail: {phrase!r}",
            )

    def test_lift_constraints_carries_task_constraints(self):
        ctx = "Pending: ship the parser. only the one file. plain english."
        lifted = " | ".join(lift_constraints(ctx)).lower()
        self.assertIn("only the one file", lifted)

    def test_presentation_stays_out_of_task_constraints(self):
        # How the answer reads is not a constraint on the work. Constraints
        # and Output are separate channels and must not bleed.
        ctx = "Pending: ship the parser. only the one file. plain english."
        lifted = " | ".join(lift_constraints(ctx)).lower()
        self.assertNotIn("plain english", lifted)
        self.assertIn("plain english", " | ".join(carry_presentation(ctx)).lower())


class TestArchiveCases(unittest.TestCase):
    """The mined patterns are where the archive says time actually goes."""

    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads(ARCHIVE_CASES.read_text(encoding="utf-8"))["cases"]
        cls.reviews = [review_case(c) for c in cls.cases]

    def test_no_case_regresses(self):
        for r in self.reviews:
            self.assertGreaterEqual(
                r.delta, 0, f"{r.id} scored worse compiled than naive"
            )

    def test_nothing_invented(self):
        for r in self.reviews:
            self.assertEqual(r.compiled.invented, [], f"{r.id} invented content")

    def test_no_constraint_dropped(self):
        for r in self.reviews:
            self.assertEqual(r.compiled.missing, [], f"{r.id} dropped a constraint")

    def test_control_case_is_left_alone(self):
        control = next(r for r in self.reviews if r.id == "ar-pass-specific")
        self.assertEqual(control.delta, 0)
        self.assertEqual(control.compiled.invented, [])

    def test_suite_shows_positive_use(self):
        s = summarize(self.reviews)
        self.assertTrue(s["positive_use"], s)
        self.assertGreater(s["lifts"], 0, s)
        self.assertEqual(s["losses"], 0, s)


if __name__ == "__main__":
    unittest.main()


class TestScopeInflation(unittest.TestCase):
    """A specific ask must not pull in standing docs it did not request.

    Found by blind CLI grading: the grader repeatedly called the
    AGENTS.md/CLAUDE.md/STRATEGY.md list unrequested scope when the user had
    already named the file to change.
    """

    def test_named_file_suppresses_standing_docs(self):
        from hooks.session_signals import project_context_paths

        self.assertEqual(
            project_context_paths("add a --verbose flag to scripts/mr_report.py"), []
        )
        self.assertEqual(project_context_paths("fix the rounding in utils.py"), [])

    def test_vague_ask_still_gets_standing_docs(self):
        from hooks.session_signals import project_context_paths

        self.assertTrue(project_context_paths("make this better"))

    def test_missed_inference_still_gets_standing_docs(self):
        from hooks.session_signals import project_context_paths

        # Even with a filename, an annoyed restatement means the agent has
        # already missed something; the standing context is worth re-reading.
        self.assertTrue(project_context_paths("i already told you, fix utils.py"))
