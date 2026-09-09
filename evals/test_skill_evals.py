"""Per-skill evals.json and workspace loop.

https://agentskills.io/skill-creation/evaluating-skills
"""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from evals.harness import skill_evals as se
from evals.harness.skill_evals import (
    SkillEvalError,
    aggregate_iteration,
    init_iteration,
    list_skill_names,
    load_evals,
    validate_payload,
    write_feedback,
    write_grading,
    write_timing,
)


class SkillEvalsJsonTests(unittest.TestCase):
    def test_every_skill_has_valid_evals_json(self) -> None:
        names = list_skill_names()
        self.assertTrue(names)
        for name in names:
            path = se.evals_path(name)
            with self.subTest(skill=name):
                self.assertTrue(path.is_file(), f"missing {path}")
                data = json.loads(path.read_text(encoding="utf-8"))
                problems = validate_payload(data, name)
                self.assertEqual(problems, [], problems)
                self.assertGreaterEqual(len(data["evals"]), 3)
                for case in data["evals"]:
                    self.assertTrue(case["prompt"].strip())
                    self.assertTrue(case["expected_output"].strip())
                    assertions = case.get("assertions") or []
                    self.assertGreaterEqual(len(assertions), 2)

    def test_intent_runtime_covers_variation_and_edges(self) -> None:
        data = load_evals("intent-runtime")
        slugs = {c["slug"] for c in data["evals"]}
        self.assertIn("yeah-fedora-kde", slugs)
        self.assertIn("make-this-reliable", slugs)
        self.assertIn("bare-lfg", slugs)
        self.assertIn("thanks-ack", slugs)
        self.assertTrue(any(c.get("maps_to") for c in data["evals"]))

    def test_unknown_key_is_rejected(self) -> None:
        problems = validate_payload(
            {
                "skill_name": "demo",
                "evals": [
                    {
                        "id": 1,
                        "prompt": "hi",
                        "expected_output": "ok",
                        "should_trigger": True,
                    }
                ],
            },
            "demo",
        )
        self.assertTrue(any("unknown keys" in p for p in problems))


class WorkspaceLoopTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.old = se.WORKSPACES
        se.WORKSPACES = Path(self.tmp.name)

    def tearDown(self) -> None:
        se.WORKSPACES = self.old

    def test_init_grade_aggregate_feedback(self) -> None:
        root = init_iteration("intent-status", 1)
        self.assertTrue((root / "eval-hows-it-going" / "with_skill" / "outputs").is_dir())
        dest = root / "eval-no-mission" / "with_skill"
        write_grading(
            dest / "grading.json",
            [
                {
                    "text": "Absence is stated in one line",
                    "passed": True,
                    "evidence": "Output is a single sentence naming no active mission",
                },
                {
                    "text": "No new mission is started",
                    "passed": False,
                    "evidence": "Output opened mission.md",
                },
            ],
        )
        write_timing(dest / "timing.json", total_tokens=1200, duration_ms=4000)
        dest_b = root / "eval-no-mission" / "without_skill"
        write_grading(
            dest_b / "grading.json",
            [
                {
                    "text": "Absence is stated in one line",
                    "passed": False,
                    "evidence": "Output started a new plan with no ledger check",
                },
                {
                    "text": "No new mission is started",
                    "passed": False,
                    "evidence": "Output opened a fresh mission",
                },
            ],
        )
        write_timing(dest_b / "timing.json", total_tokens=800, duration_ms=2500)
        bench = aggregate_iteration("intent-status", 1)
        self.assertIn("with_skill", bench["run_summary"])
        self.assertIn("without_skill", bench["run_summary"])
        self.assertIn("delta", bench["run_summary"])
        self.assertGreater(
            bench["run_summary"]["delta"]["pass_rate"],
            0,
        )
        path = write_feedback(
            "intent-status",
            1,
            {"eval-no-mission": "Started a mission instead of stopping."},
        )
        notes = json.loads(path.read_text())
        self.assertEqual(
            notes["eval-no-mission"],
            "Started a mission instead of stopping.",
        )

    def test_empty_evidence_rejected(self) -> None:
        dest = Path(self.tmp.name) / "grading.json"
        with self.assertRaises(SkillEvalError):
            write_grading(
                dest,
                [{"text": "has a chart", "passed": True, "evidence": "   "}],
            )


if __name__ == "__main__":
    unittest.main()
