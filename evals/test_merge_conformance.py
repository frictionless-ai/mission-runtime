"""Conformance: one runtime covers classify, infer expansion, and pass-through."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from evals.harness.classify import classify, expansion
from evals.harness.hook_client import hook_marked, run_hook

ROOT = Path(__file__).resolve().parents[1]


class MergeConformanceTests(unittest.TestCase):
    def test_already_structured_prompt_skips(self) -> None:
        msg = (
            "Outcome: rename the helper. Constraint: don't touch tests. "
            "Check: unittest discover passes."
        )
        self.assertEqual(classify(msg), "skip")

    def test_skip_acks_and_protected(self) -> None:
        for msg in ("thanks", "ok", "/help", "rm -rf /tmp/foo", "./scripts/build.sh"):
            self.assertEqual(classify(msg), "skip", msg)

    def test_task_fragments(self) -> None:
        for msg in (
            "yeah do that but only fedora",
            "bro why is this broken",
            "fix this",
            "no, not that one",
        ):
            self.assertEqual(classify(msg), "task", msg)

    def test_mission_outcomes(self) -> None:
        for msg in (
            "make this reliable",
            "get it production-ready",
            "take ownership of the Linux setup",
            "clean up this codebase",
            "/mission",
            "please continue the plan, you're still not done",
            "choose the next ce skill and continue",
            "tired of handholding this",
            "stop missing the obvious, connect the dots",
        ):
            self.assertEqual(classify(msg), "mission", msg)

    def test_bare_slash_skips_slash_plus_english_does_not(self) -> None:
        self.assertEqual(classify("/lfg"), "skip")
        self.assertEqual(classify("/ce-plan"), "skip")
        self.assertEqual(
            classify("/browser-automation confirm the webui works properly"),
            "task",
        )

    def test_named_micro_edit_does_not_expand(self) -> None:
        msg = "fix the typo in README line 4"
        self.assertEqual(classify(msg), "task")
        self.assertEqual(expansion(msg, adjacent_fragile=False), "none")

    def test_fragile_sibling_is_entailed(self) -> None:
        msg = "rename the login button label"
        self.assertEqual(expansion(msg, adjacent_fragile=True), "entailed")

    def test_skip_never_expands(self) -> None:
        self.assertEqual(expansion("thanks", adjacent_fragile=True), "none")

    def test_hook_marks_task_and_names_intent_runtime(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = run_hook("make the ui better", session_id="merge", state_dir=tmp)
        self.assertTrue(hook_marked(result))
        ctx = (result.get("hookSpecificOutput") or {}).get("additionalContext") or ""
        self.assertIn("intent-runtime", ctx)

    def test_collaborator_rule_is_the_core(self) -> None:
        rule = (
            "If a competent human collaborator could infer what the user "
            "is trying to accomplish, infer it too, supply the missing "
            "professional workflow, and do the work."
        )
        skill = (ROOT / "skills/intent-runtime/SKILL.md").read_text()
        self.assertIn(rule, skill)
        self.assertLess(skill.find(rule), skill.find("## Pipeline"))
        agents = (ROOT / "AGENTS.md").read_text()
        self.assertIn(rule, agents)

    def test_instruction_surfaces_agree_on_hybrid(self) -> None:
        skill = (ROOT / "skills/intent-runtime/SKILL.md").read_text()
        engineer = (ROOT / "agents/prompt-engineer.md").read_text()
        generic = (ROOT / "references/models/generic.md").read_text()
        google = (ROOT / "references/models/google.md").read_text()
        adapters = (
            ROOT / "skills/intent-runtime/references/adapters.md"
        ).read_text()
        for surface, text in (("skill", skill), ("prompt-engineer", engineer)):
            self.assertNotIn("one delimiter", text.lower(), surface)
            self.assertNotIn("Markdown or XML, not both", text, surface)
        self.assertIn("XML wraps only recovered", generic)
        self.assertNotIn("Markdown or XML, not both", generic)
        self.assertIn("one delimiter", google.lower())
        self.assertIn("does not change portable-base", google)
        self.assertIn("Objective, Why, Recovered context", adapters)
        self.assertIn("You have no conversation.", engineer)
        self.assertIn("Do not add motives", engineer)

    def test_skill_files_exist(self) -> None:
        for rel in (
            "skills/intent-runtime/SKILL.md",
            "skills/intent-runtime/references/infer-adjacent.md",
            "skills/intent-runtime/references/session-inference.md",
            "skills/intent-runtime/references/classify.md",
            "skills/intent-runtime/references/execution-contract.md",
            "skills/intent-runtime/references/intent-contract.md",
            "skills/infer-intent/SKILL.md",
            "skills/prompt-uplift/SKILL.md",
            "skills/mission/SKILL.md",
            "agents/prompt-engineer.md",
            "agents/implementation-engineer.md",
        ):
            self.assertTrue((ROOT / rel).is_file(), rel)


if __name__ == "__main__":
    unittest.main()
