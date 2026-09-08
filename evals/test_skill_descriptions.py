"""Description trigger evals.

https://agentskills.io/skill-creation/optimizing-descriptions
"""

from __future__ import annotations

import unittest

from evals.harness.skill_descriptions import (
    description_of,
    load_queries,
    near_miss_hits,
    queries_path,
    split_queries,
    validate_queries,
)
from evals.harness.skill_evals import list_skill_names


class DescriptionPrincipleTests(unittest.TestCase):
    def test_every_description_is_imperative_and_bounded(self) -> None:
        for name in list_skill_names():
            desc = description_of(name)
            with self.subTest(skill=name):
                self.assertTrue(desc.startswith("Use this skill when"), desc[:80])
                self.assertGreaterEqual(len(desc), 40)
                self.assertLessEqual(len(desc), 1024)
                lowered = desc.lower()
                self.assertTrue(
                    "skip " in lowered or "do not " in lowered or "don't " in lowered,
                    "needs a when-not boundary",
                )
                self.assertNotIn("<", desc)


class TriggerQueryTests(unittest.TestCase):
    def test_every_skill_has_train_val_holdout(self) -> None:
        for name in list_skill_names():
            with self.subTest(skill=name):
                trigger = load_queries(queries_path(name, "trigger"))
                self.assertEqual(validate_queries(trigger), [])
                self.assertGreaterEqual(len(trigger), 20)
                pos = sum(1 for r in trigger if r["should_trigger"])
                neg = len(trigger) - pos
                self.assertGreaterEqual(pos, 8)
                self.assertGreaterEqual(neg, 8)
                train = load_queries(queries_path(name, "train"))
                val = load_queries(queries_path(name, "validation"))
                self.assertEqual(validate_queries(train, min_n=8), [])
                self.assertEqual(validate_queries(val, min_n=6), [])
                expected_train, expected_val = split_queries(trigger)
                self.assertEqual(
                    [r["query"] for r in train],
                    [r["query"] for r in expected_train],
                    "train split drifted; run scripts/skill_description.py split",
                )
                self.assertEqual(
                    [r["query"] for r in val],
                    [r["query"] for r in expected_val],
                )
                hold = load_queries(queries_path(name, "holdout"))
                self.assertEqual(validate_queries(hold, min_n=6), [])
                overlap = {r["query"] for r in trigger} & {r["query"] for r in hold}
                self.assertEqual(overlap, set(), "holdout must be fresh queries")
                desc = description_of(name)
                hits, n_neg = near_miss_hits(desc, trigger)
                self.assertGreaterEqual(
                    hits,
                    max(4, n_neg // 2),
                    f"negatives too easy: {hits}/{n_neg}",
                )

    def test_splits_are_stratified(self) -> None:
        for name in list_skill_names():
            train = load_queries(queries_path(name, "train"))
            val = load_queries(queries_path(name, "validation"))
            with self.subTest(skill=name):
                for rows in (train, val):
                    pos = sum(1 for r in rows if r["should_trigger"])
                    neg = len(rows) - pos
                    self.assertGreaterEqual(pos, 1)
                    self.assertGreaterEqual(neg, 1)
                    self.assertLess(abs(pos - neg) / max(pos, neg), 0.5)


class QuerySchemaTests(unittest.TestCase):
    def test_rejects_unknown_keys(self) -> None:
        problems = validate_queries(
            [{"query": "hi", "should_trigger": True, "expected": "no"}]
            + [{"query": f"x{i}", "should_trigger": False} for i in range(8)]
            + [{"query": f"y{i}", "should_trigger": True} for i in range(8)],
            min_n=16,
        )
        self.assertTrue(any("unknown keys" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
