#!/usr/bin/env python3
"""Print the subagent dispatch trace for one Reddit gold pair (or a raw message).

Usage (from repo root):

    python3 evals/run_trace.py reddit-tiktok-ideas
    python3 evals/run_trace.py --message 'continue' --context 'finish the tests' --executor fork
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from evals.harness.dispatch import run_uplift

HERE = Path(__file__).resolve().parent
PAIRS = json.loads((HERE / "reddit-pairs" / "pairs.json").read_text())


def _pair(case_id: str) -> dict:
    for pair in PAIRS["pairs"]:
        if pair["id"] == case_id:
            return pair
    known = ", ".join(p["id"] for p in PAIRS["pairs"])
    raise SystemExit(f"unknown case {case_id!r}. known: {known}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_id", nargs="?", help="id from evals/reddit-pairs/pairs.json")
    parser.add_argument("--all", action="store_true", help="print a one-line trace for every pair")
    parser.add_argument("--message", help="raw message (overrides case_id)")
    parser.add_argument("--context", default="", help="session context")
    parser.add_argument("--executor", default="fork", choices=("self", "fork"))
    parser.add_argument(
        "--target-model",
        default="",
        help="optional snapshot; omit to skip model-specific rendering",
    )
    args = parser.parse_args(argv)

    if args.all:
        for pair in PAIRS["pairs"]:
            with tempfile.TemporaryDirectory() as tmp:
                trace = run_uplift(
                    pair["lazy_message"],
                    session_context=pair.get("session_context", ""),
                    executor=pair.get("executor", "fork"),
                    target_model=args.target_model or None,
                    state_dir=tmp,
                )
            print(
                f"{pair['id']}\tagents={trace.agents()}\t"
                f"action={trace.contract.requested_action if trace.contract else '-'}\t"
                f"gaps={trace.gaps}"
            )
        return 0

    if args.message:
        message = args.message
        context = args.context
        executor = args.executor
        target = args.target_model or None
        label = "<raw>"
    elif args.case_id:
        pair = _pair(args.case_id)
        message = pair["lazy_message"]
        context = pair.get("session_context", "")
        executor = pair.get("executor", "fork")
        target = args.target_model or None
        label = pair["id"]
    else:
        parser.print_help()
        return 2

    with tempfile.TemporaryDirectory() as tmp:
        trace = run_uplift(
            message,
            session_context=context,
            executor=executor,
            target_model=target,
            state_dir=tmp,
        )

    print(f"# {label}")
    print(f"hook_marked: {trace.hook_marked}")
    print(f"route: {trace.route_expect}  reasons={trace.route_reasons}  gaps={trace.gaps}")
    print(f"agents: {trace.agents()}")
    if trace.contract:
        print("requested_action:", trace.contract.requested_action)
        print("objective:", trace.contract.objective)
    print("--- compiled_prompt ---")
    print(trace.compiled_prompt)
    print("--- execution_hints ---")
    print(json.dumps(trace.execution_hints, indent=2))
    engineer = trace.payload_for("prompt-engineer")
    if engineer:
        print("--- prompt-engineer keys ---")
        print(sorted(engineer.keys()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
