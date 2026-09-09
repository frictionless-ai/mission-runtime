"""Tests for scripts/make_prompt_eval.py (vendored from Majkey25)."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def _load():
    path = REPO / "scripts" / "make_prompt_eval.py"
    spec = importlib.util.spec_from_file_location("make_prompt_eval", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


class PromptEval(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = _load()

    def args(self, **kwargs):
        defaults = dict(
            prompt_type="coding",
            model="test-model",
            runtime="test-runtime",
            title=None,
            minimal=None,
            candidate=None,
            out="-",
        )
        defaults.update(kwargs)
        return self.m.EvalArgs(**defaults)

    def test_manifest_contains_three_comparable_variants(self):
        manifest = self.m.build_manifest(self.args())
        self.assertEqual(
            ["baseline", "minimal", "candidate"],
            [variant["id"] for variant in manifest["variants"]],
        )
        self.assertGreaterEqual(len(manifest["cases"]), 7)
        self.assertIn("unsupported_specificity", manifest["metrics"])

    def test_manifest_reads_prompt_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            minimal = root / "minimal.txt"
            candidate = root / "candidate.txt"
            minimal.write_text("minimal prompt", encoding="utf-8")
            candidate.write_text("candidate prompt", encoding="utf-8")
            manifest = self.m.build_manifest(
                self.args(minimal=str(minimal), candidate=str(candidate))
            )
            self.assertEqual("minimal prompt", manifest["variants"][1]["prompt"])
            self.assertEqual("candidate prompt", manifest["variants"][2]["prompt"])

    def test_main_writes_valid_json_to_new_file(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "eval.json"
            with redirect_stdout(StringIO()):
                result = self.m.main(["--type", "general", "--out", str(output)])
            self.assertEqual(0, result)
            self.assertIsInstance(json.loads(output.read_text(encoding="utf-8")), dict)

    def test_main_stdout_is_ascii_safe(self):
        stream = StringIO()
        with redirect_stdout(stream):
            result = self.m.main(["--title", "Příliš žluťoučký", "--out", "-"])
        self.assertEqual(0, result)
        self.assertTrue(stream.getvalue().isascii())
        self.assertEqual("Příliš žluťoučký", json.loads(stream.getvalue())["title"])

    def test_main_preserves_existing_source_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "minimal.txt"
            source.write_text("keep me", encoding="utf-8")
            with redirect_stderr(StringIO()):
                result = self.m.main(["--minimal", str(source), "--out", str(source)])
            self.assertEqual(2, result)
            self.assertEqual("keep me", source.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
