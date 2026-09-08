#!/usr/bin/env python3
"""Validate a live-eval scorecard and write live-runs + optional workspace files."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REQUIRED = (
    "id",
    "source",
    "executor",
    "consulted_skill",
    "route",
    "gaps",
    "contract",
    "compiled_prompt",
    "isolation",
    "pass",
    "fail_reasons",
)
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "evals" / "live-runs"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evals.harness.skill_evals import (  # noqa: E402
    arm_dir,
    case_slug,
    load_evals,
    write_grading,
    write_timing,
)


def _assertion_results(data: dict, case: dict | None) -> list[dict]:
    raw = data.get("assertion_results")
    if isinstance(raw, list) and raw:
        return raw
    reasons = data.get("fail_reasons") or []
    passed = bool(data.get("pass"))
    texts = (case or {}).get("assertions") or ["Case matches expected_output"]
    if passed:
        return [
            {
                "text": text,
                "passed": True,
                "evidence": "Live scorecard marked pass; fail_reasons empty",
            }
            for text in texts
        ]
    evidence = "; ".join(str(r) for r in reasons) or "Live scorecard marked fail"
    return [{"text": text, "passed": False, "evidence": evidence} for text in texts]


def _write_workspace(data: dict, args: argparse.Namespace) -> Path | None:
    skill = args.skill or data.get("skill_name")
    eval_id = args.eval_id if args.eval_id is not None else data.get("eval_id")
    arm = args.arm or data.get("arm")
    iteration = args.iteration
    if not skill or eval_id is None or not arm:
        return None
    case = next((c for c in load_evals(skill)["evals"] if c["id"] == int(eval_id)), None)
    if case is None:
        print(f"no eval id {eval_id} in {skill}", file=sys.stderr)
        return None
    slug = case_slug(case)
    dest = arm_dir(skill, iteration, slug, arm)
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "outputs").mkdir(exist_ok=True)
    write_grading(dest / "grading.json", _assertion_results(data, case))
    timing = data.get("timing") or {}
    write_timing(
        dest / "timing.json",
        int(timing.get("total_tokens") or 0),
        int(timing.get("duration_ms") or 0),
        source="live-skill",
    )
    meta = {
        "id": data.get("id"),
        "source": data.get("source"),
        "route": data.get("route"),
        "pass": data.get("pass"),
        "fail_reasons": data.get("fail_reasons"),
        "consulted_skill": data.get("consulted_skill"),
    }
    if data.get("ab"):
        meta["ab"] = data["ab"]
    (dest / "outputs" / "scorecard-meta.json").write_text(
        json.dumps(meta, indent=2) + "\n"
    )
    return dest / "grading.json"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill", help="skill directory name for workspace write")
    parser.add_argument("--iteration", type=int, default=1)
    parser.add_argument("--eval-id", type=int)
    parser.add_argument("--arm", choices=("with_skill", "without_skill", "old_skill"))
    args = parser.parse_args()
    data = json.load(sys.stdin)
    missing = [k for k in REQUIRED if k not in data]
    if missing:
        print(f"missing keys: {missing}", file=sys.stderr)
        return 2
    if data.get("source") != "live-skill":
        print('source must be "live-skill"', file=sys.stderr)
        return 2
    if data.get("route") not in {"uplift", "pass"}:
        print("route must be uplift or pass", file=sys.stderr)
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{data['id']}.json"
    path.write_text(json.dumps(data, indent=2) + "\n")
    print(path)
    workspace = _write_workspace(data, args)
    if workspace:
        print(workspace)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
