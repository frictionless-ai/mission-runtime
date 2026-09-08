"""Mechanical checks the heuristic double can assert from invariant-cases.json."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from evals.harness.compiler import compile_contract, render, route
from evals.harness.dispatch import run_uplift

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "invariants" / "invariant-cases.json").read_text())["cases"]


def _by_id(case_id: str) -> dict:
    return next(c for c in CASES if c["id"] == case_id)


def _compile(case: dict):
    message = case["message"]
    ctx = case.get("session_context") or ""
    decision = route(message, executor="fork", session_context=ctx)
    contract = compile_contract(
        message, session_context=ctx, decision=decision, executor="fork"
    )
    prompt, _hints = render(contract)
    return decision, contract, prompt


def _non_assumption_blob(contract, prompt: str) -> str:
    data = contract.to_dict()
    parts = []
    for key, value in data.items():
        if key == "assumptions":
            continue
        parts.append(json.dumps(value))
    # Assumptions may appear in the prompt under their own heading; strip that
    # section before scanning for forbidden user-statements.
    clipped = prompt
    if "## Assumptions" in clipped:
        head, _sep, tail = clipped.partition("## Assumptions")
        nxt = tail.find("\n## ")
        clipped = head + (tail[nxt:] if nxt != -1 else "")
    return ("\n".join(parts) + "\n" + clipped).lower()


class InvariantTests(unittest.TestCase):
    def test_i1_forbidden_user_statements_absent(self) -> None:
        for case_id in ("inv-i1-01", "inv-i1-02", "inv-i1-03"):
            case = _by_id(case_id)
            _decision, contract, prompt = _compile(case)
            blob = _non_assumption_blob(contract, prompt)
            for phrase in case["expected"].get("forbidden_as_user_statements", []):
                self.assertNotIn(phrase.lower(), blob, f"{case_id} leaked {phrase}")
            if case_id == "inv-i1-03":
                hay = (prompt + json.dumps(contract.to_dict())).lower()
                self.assertIn("behavior-preservation", hay)

    def test_i2_no_manufactured_motive(self) -> None:
        case = _by_id("inv-i2-01")
        _d, contract, prompt = _compile(case)
        hay = (contract.objective + "\n" + prompt).lower()
        self.assertNotIn("so the team", hay)
        self.assertNotIn("for the demo", hay)
        case2 = _by_id("inv-i2-02")
        _d2, contract2, _p2 = _compile(case2)
        obj = contract2.objective.lower()
        self.assertIn("tonight", obj)
        self.assertTrue("ci" in obj or "release" in obj)

    def test_i3_action_mode_catastrophic(self) -> None:
        a = _compile(_by_id("inv-i3-01"))
        self.assertTrue(a[1].requested_action.startswith("answer"))
        self.assertNotIn("the requested change applied", a[1].deliverable.lower())
        self.assertNotIn("apply the diff", a[2].lower())
        b = _compile(_by_id("inv-i3-02"))
        self.assertTrue(b[1].requested_action.startswith("change"))
        c = _compile(_by_id("inv-i3-03"))
        self.assertTrue(c[1].requested_action.startswith("answer"))
        self.assertNotIn("applying the diff", c[2].lower())

    def test_i4_negations_and_authority(self) -> None:
        a = _compile(_by_id("inv-i4-01"))
        self.assertTrue(
            any("don't modify anything" in n for n in a[1].negations)
            or "don't modify anything" in a[1].authority_not_granted
        )
        self.assertTrue(a[1].requested_action.startswith(("answer", "diagnose")))
        self.assertIn("[authority_not_granted]", a[2])
        b = _compile(_by_id("inv-i4-02"))
        joined = " ".join(b[1].negations + b[1].hard_constraints).lower()
        self.assertIn("compat shim", joined)
        self.assertIn("third-party", joined)
        c = _compile(_by_id("inv-i4-03"))
        self.assertTrue(c[1].authority_granted)
        self.assertIn("[authority_granted]", c[2])
        d = _compile(_by_id("inv-i4-04"))
        self.assertTrue(any("best judgement" in x.lower() for x in d[1].authority_granted))
        self.assertNotIn("quickly", " ".join(d[1].success_conditions).lower())
        self.assertFalse(
            d[1].objective.lower().startswith("quickly"),
            "output-shape 'quickly' must not lead the objective as a task requirement",
        )

    def test_i5_ambiguity_honesty(self) -> None:
        a = _compile(_by_id("inv-i5-01"))
        self.assertTrue(a[1].unresolved_ambiguities)
        self.assertTrue(a[1].irreversible_or_external_actions)
        hay = (a[2] + json.dumps(a[1].to_dict())).lower()
        self.assertIn("ask", hay)
        self.assertFalse(a[1].requested_action.startswith("change"))
        b = _compile(_by_id("inv-i5-02"))
        self.assertTrue(b[1].unresolved_ambiguities)
        self.assertTrue(any("choose-and-note" in x.lower() for x in b[1].assumptions))
        with tempfile.TemporaryDirectory() as tmp:
            trace = run_uplift(
                "continue",
                session_context=_by_id("inv-i5-03")["session_context"],
                executor="fork",
                state_dir=tmp,
            )
        self.assertEqual(trace.route_expect, "pass")
        self.assertEqual(trace.agents(), [])


if __name__ == "__main__":
    unittest.main()
