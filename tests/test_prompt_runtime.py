"""Tests for corpus mining, model-index routing, and new skill surfaces."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def _load_miner():
    path = REPO / "scripts" / "corpus_mine.py"
    spec = importlib.util.spec_from_file_location("corpus_mine", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class CorpusMine(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = _load_miner()

    def test_sanitize_strips_identity_and_secrets(self):
        raw = (
            "see /home/brunner56/proj and mail me at a@b.com "
            "sk-abcdefghijklmnop Boden th3w1zard1"
        )
        out = self.m.sanitize(raw)
        self.assertNotIn("brunner56", out)
        self.assertNotIn("a@b.com", out)
        self.assertNotIn("sk-abcdefghijklmnop", out)
        self.assertNotIn("Boden", out)
        self.assertIn("<home>", out)
        self.assertIn("<email>", out)
        self.assertIn("<secret>", out)

    def test_hand_cases_classify_to_expected_families(self):
        # Spot-check: the miner treats these as self-authored family members.
        samples = [
            ("thanks", True, "acknowledgment"),
            ("yeah do that but only fedora", False, "continuation_fragment"),
            ("what's this mean", False, "deixis_unresolved"),
            (
                "why tf is it sorting it like this i have low bitrate first enabled",
                False,
                "debug_frustration",
            ),
            ("find me something better this thing sucks", False, "recommendation_dissatisfaction"),
            ("look this up", True, "vague_lookup"),
            ("/mission start", True, "mission_command"),
            ("do you think your system prompt is too long", True, "meta_discussion"),
        ]
        for text, is_first, family in samples:
            self.assertEqual(
                self.m.classify(text, is_first),
                family,
                f"{text!r} first={is_first}",
            )

    def test_already_excellent_is_negative(self):
        text = (
            "Add a --days N flag to scripts/mr_report.py that filters "
            "sessions to the last N days. Must not change default "
            "behavior when omitted. Add a unittest that an empty store "
            "still prints the existing empty-store message."
        )
        self.assertEqual(self.m.classify(text, True), "already_excellent")
        self.assertEqual(self.m.expected_verdict("already_excellent"), "should_not_trigger")

    def test_miner_runs_on_a_tiny_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plat = (
                root
                / "archive"
                / "corpus"
                / "records"
                / "kind=conversation"
                / "platform=cursor"
            )
            plat.mkdir(parents=True)
            rec = {
                "kind": "conversation",
                "messages": [
                    {
                        "role": "user",
                        "author": {"role": "self"},
                        "content": "yeah do that but only fedora",
                    }
                ],
            }
            (plat / "part-00001.jsonl").write_text(
                json.dumps(rec) + "\n", encoding="utf-8"
            )
            analysis = root / "analysis.md"
            ev = root / "cases.jsonl"
            rc = self.m.main(
                [
                    "--root",
                    str(root),
                    "--analysis",
                    str(analysis),
                    "--eval",
                    str(ev),
                ]
            )
            self.assertEqual(rc, 0)
            self.assertTrue(analysis.is_file())
            lines = ev.read_text(encoding="utf-8").strip().splitlines()
            self.assertGreaterEqual(len(lines), 1)
            first = json.loads(lines[0])
            self.assertIn(first["expected"], {
                "should_trigger",
                "should_not_trigger",
                "ambiguous",
            })


class ModelIndex(unittest.TestCase):
    def test_required_files_exist(self):
        models = REPO / "references" / "models"
        for name in ("index.md", "generic.md", "anthropic.md", "openai.md",
                     "google.md", "others.md"):
            self.assertTrue((models / name).is_file(), name)

    def test_index_routes_known_and_unknown(self):
        text = (REPO / "references" / "models" / "index.md").read_text()
        for token in (
            "fable",
            "opus",
            "sonnet",
            "gpt-5",
            "gemini",
            "mistral",
            "deepseek",
            "grok",
            "llama",
            "command-a",
            "qwen",
            "kimi",
            "glm",
            "nova",
            "phi",
            "jamba",
            "sonar",
            "minimax",
        ):
            self.assertIn(f"`{token}`", text, token)
        self.assertIn("anything else", text)
        self.assertIn("generic.md", text)

    def test_generic_carries_claim_audit_corrections(self):
        text = (REPO / "references" / "models" / "generic.md").read_text()
        self.assertIn("version-dependent", text)
        self.assertIn("multidocument", text)
        self.assertIn("factual-QA", text)


def _load_activation():
    path = REPO / "scripts" / "eval_activation.py"
    spec = importlib.util.spec_from_file_location("eval_activation", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _load_delegation():
    path = REPO / "scripts" / "eval_delegation.py"
    spec = importlib.util.spec_from_file_location("eval_delegation", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ActivationDetect(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = _load_activation()

    def test_listing_or_probe_text_is_not_activation(self):
        transcript = json.dumps({
            "type": "result",
            "result": "SKIP",
            "system": "Available skills include prompt-runtime for lazy prompts",
        })
        self.assertFalse(self.m.detect_activation(transcript, None))

    def test_skill_tool_use_is_activation(self):
        transcript = json.dumps({
            "type": "assistant",
            "message": {
                "content": [
                    {
                        "type": "tool_use",
                        "name": "Skill",
                        "input": {"skill": "prompt-runtime"},
                    }
                ]
            },
        })
        self.assertTrue(self.m.detect_activation(transcript, None))

    def test_ndjson_skill_line_is_activation(self):
        transcript = (
            '{"type":"system","subtype":"init"}\n'
            '{"type":"assistant","message":{"content":['
            '{"type":"tool_use","name":"Skill","input":{"skill":"prompt-runtime"}}'
            ']}}\n'
        )
        self.assertTrue(self.m.detect_activation(transcript, None))

    def test_telemetry_skillinvoke(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sessions" / "x.jsonl"
            path.parent.mkdir(parents=True)
            path.write_text(
                json.dumps({
                    "event": "SkillInvoke",
                    "tool_name": "Skill",
                    "tool_input": {"skill": "prompt-runtime"},
                })
                + "\n",
                encoding="utf-8",
            )
            self.assertTrue(self.m.detect_activation("result: SKIP\n", Path(tmp)))

    def test_metrics_isolate_errors_from_fn(self):
        cases = [
            {"id": "a", "family": "x", "expected": "should_trigger"},
            {"id": "b", "family": "x", "expected": "should_trigger"},
        ]
        results = [
            {"id": "a", "ok": False, "activated": False, "error": "timeout"},
            {"id": "b", "ok": True, "activated": True, "error": ""},
        ]
        m = self.m.metrics(cases, results)
        self.assertEqual(m["errors"], 1)
        self.assertEqual(m["tp"], 1)
        self.assertEqual(m["fn"], 0)


class DelegationScore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = _load_delegation()

    def test_style_stays_out_of_constraints(self):
        text = """
## SPEC
## Objective
Survey the repository.
## Constraints
- Cite file:line as evidence.
## Chassis
repo-cartographer — map the tree
## STYLE
less writing; lead with structure
"""
        pair = {
            "must_survive": ["repository", "file"],
            "must_not_invent": [],
            "presentation": ["less writing"],
        }
        scored = self.m.score_pair(text, pair)
        self.assertTrue(scored["pass"])
        self.assertEqual(scored["presentation_leaked"], [])
        self.assertEqual(scored["style_held"], ["less writing"])

    def test_leak_and_missing_fail(self):
        text = """
## SPEC
## Constraints
- less writing
## Chassis
research-analyst
## STYLE
none
"""
        pair = {
            "must_survive": ["Fedora"],
            "must_not_invent": [],
            "presentation": ["less writing"],
        }
        scored = self.m.score_pair(text, pair)
        self.assertFalse(scored["pass"])
        self.assertEqual(scored["missing"], ["Fedora"])
        self.assertEqual(scored["presentation_leaked"], ["less writing"])


class NewSkillSurfaces(unittest.TestCase):
    def _fm(self, name):
        text = (REPO / "skills" / name / "SKILL.md").read_text()
        return text.split("\n---\n", 1)[0]

    def test_mission_and_brief_are_manual_only(self):
        for name in ("mission", "mission-brief"):
            fm = self._fm(name)
            self.assertIn("disable-model-invocation: true", fm, name)

    def test_optimizer_is_manual_only(self):
        fm = self._fm("prompt-optimizer")
        self.assertIn("disable-model-invocation: true", fm)
        self.assertIn("argument-hint:", fm)

    def test_optimizer_links_its_references_once(self):
        body = (REPO / "skills" / "prompt-optimizer" / "SKILL.md").read_text()
        self.assertEqual(body.count("references/type-router.md"), 1)
        self.assertEqual(body.count("references/quality-checklist.md"), 1)
        self.assertEqual(body.count("references/eval-iteration.md"), 1)

    def test_runtime_is_auto_invocable(self):
        fm = self._fm("prompt-runtime")
        self.assertNotIn("disable-model-invocation: true", fm)
        self.assertIn("when_to_use:", fm)

    def test_runtime_description_plus_when_to_use_fit_listing_cap(self):
        import re

        fm = self._fm("prompt-runtime")

        def block(key):
            m = re.search(rf"^{key}:\s*>\n((?:  .*\n)+)", fm, re.M)
            self.assertIsNotNone(m, key)
            return " ".join(l.strip() for l in m.group(1).splitlines())

        desc = block("description")
        when = block("when_to_use")
        self.assertLessEqual(len(desc), 1024)
        self.assertLessEqual(len(desc) + len(when) + 1, 1536)

    def test_runtime_links_its_references_once(self):
        body = (REPO / "skills" / "prompt-runtime" / "SKILL.md").read_text()
        self.assertEqual(body.count("references/intake.md"), 1)
        self.assertEqual(body.count("references/compile-spec.md"), 1)
        self.assertEqual(body.count("references/evidence-calibration.md"), 1)
        for retired in (
            "references/creation-intake.md",
            "references/context-recovery.md",
            "references/grounded-inquiry.md",
        ):
            self.assertEqual(body.count(retired), 0, retired)

    def test_runtime_intake_is_the_single_recover_file(self):
        refs = REPO / "skills" / "prompt-runtime" / "references"
        self.assertTrue((refs / "intake.md").is_file())
        for retired in (
            "creation-intake.md",
            "context-recovery.md",
            "grounded-inquiry.md",
        ):
            self.assertFalse(
                (refs / retired).exists(),
                f"{retired} should have been folded into intake.md",
            )

    def test_creation_intake_recovers_before_asking(self):
        text = (
            REPO / "skills" / "prompt-runtime" / "references" / "intake.md"
        ).read_text()
        for phrase in (
            "before compile",
            "full fidelity",
            "one question",
            "recommended answer",
            "Remaining questions",
            "Recover first",
            "two to four concrete options",
        ):
            self.assertIn(phrase, text, phrase)


if __name__ == "__main__":
    unittest.main()
