"""Agent Skills spec: https://agentskills.io/specification"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"

ALLOWED_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
TICK_PATH_RE = re.compile(r"`(\.\./[^`]+)`")


def _parse_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("frontmatter not closed")
    raw = text[4:end]
    body = text[end + 5 :]
    data: dict = {}
    key = None
    folded: list[str] = []
    in_meta = False
    meta: dict[str, str] = {}
    for line in raw.splitlines():
        if in_meta:
            m = re.match(r"^  ([A-Za-z0-9_-]+):\s*(.*)$", line)
            if m:
                meta[m.group(1)] = m.group(2).strip().strip('"')
                continue
            in_meta = False
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m:
            if key == "description" and folded:
                data["description"] = " ".join(s for s in folded if s)
                folded = []
            key = m.group(1)
            val = m.group(2).strip()
            if key == "metadata":
                in_meta = True
                data["metadata"] = meta
                continue
            if key == "description" and val in {">", ">-", "|", "|-"}:
                folded = []
                continue
            data[key] = val.strip('"')
            continue
        if key == "description":
            folded.append(line.strip())
    if key == "description" and folded:
        data["description"] = " ".join(s for s in folded if s)
    if meta and "metadata" not in data:
        data["metadata"] = meta
    return data, body


class AgentSkillsSpecTests(unittest.TestCase):
    def test_every_skill_matches_agentskills_io(self) -> None:
        dirs = sorted(p for p in SKILLS.iterdir() if (p / "SKILL.md").is_file())
        self.assertTrue(dirs)
        for skill_dir in dirs:
            text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
            data, body = _parse_frontmatter(text)
            with self.subTest(skill=skill_dir.name):
                extra = set(data) - ALLOWED_KEYS
                self.assertEqual(extra, set(), f"non-spec keys: {extra}")
                name = data.get("name") or ""
                self.assertLessEqual(len(name), 64)
                self.assertRegex(name, NAME_RE)
                self.assertEqual(name, skill_dir.name)
                desc = data.get("description") or ""
                self.assertGreaterEqual(len(desc), 1)
                self.assertLessEqual(len(desc), 1024)
                self.assertIn("license", data)
                compat = data.get("compatibility")
                if compat is not None:
                    self.assertGreaterEqual(len(compat), 1)
                    self.assertLessEqual(len(compat), 500)
                tools = data.get("allowed-tools")
                if tools is not None:
                    self.assertIsInstance(tools, str)
                    self.assertNotIn("\n", tools)
                meta = data.get("metadata") or {}
                for k, v in meta.items():
                    self.assertIsInstance(k, str)
                    self.assertIsInstance(v, str)
                lines = text.splitlines()
                self.assertLessEqual(len(lines), 500)
                for href in LINK_RE.findall(body):
                    if href.startswith(("http://", "https://", "#")):
                        continue
                    self.assertFalse(href.startswith("../"), href)
                    self.assertNotIn("/../", href)
                for path in TICK_PATH_RE.findall(body):
                    self.fail(f"skill-root relative paths only, found {path}")
                self.assertNotIn(
                    "${CLAUDE_PLUGIN_ROOT}/skills/",
                    body,
                    "name the sibling skill; do not path into another skill",
                )


if __name__ == "__main__":
    unittest.main()
