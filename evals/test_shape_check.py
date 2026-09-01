"""Compile-spec skeleton: checker, renderer, inspector."""

from __future__ import annotations

import unittest

from evals.harness.compiler import compile_contract, render, route
from evals.harness.inspector import review_case, third_template_fails
from evals.harness.shape_check import NA_WHY, check_shape


def _render(message: str, ctx: str = "") -> str:
    decision = route(message, executor="fork", session_context=ctx)
    contract = compile_contract(
        message, session_context=ctx, decision=decision, executor="fork"
    )
    prompt, _hints = render(contract)
    return prompt


class ShapeCheckTests(unittest.TestCase):
    def test_valid_skeleton_passes(self) -> None:
        prompt = _render("recommend a fedora kde visual diff tool")
        result = check_shape(prompt)
        self.assertTrue(result.ok, result.reasons)
        self.assertIn("## Objective", prompt)
        self.assertIn("## Recovered context", prompt)
        self.assertIn("## Chassis", prompt)
        self.assertNotIn("## Task", prompt)
        self.assertNotIn("## Done when", prompt)

    def test_third_template_fails(self) -> None:
        bad = "## Task\nmake it better\n\n## Done when\ndone"
        self.assertFalse(check_shape(bad).ok)
        self.assertTrue(third_template_fails(bad))

    def test_recovered_in_objective_fails(self) -> None:
        bad = (
            "## Objective\nUser: I only use Fedora KDE. Recommend a tool.\n\n"
            "## Why\n"
            + NA_WHY
            + "\n\n## Recovered context\nn/a\n\n"
            "## Constraints\nn/a\n\n## Scope\nn/a\n\n## Non-goals\nn/a\n\n"
            "## Evidence\nn/a\n\n## Output\nn/a\n\n## Assumptions\nn/a\n\n"
            "## Chassis\ncommissioned-analyst — fallback"
        )
        self.assertIn("recovered text in Objective", check_shape(bad).reasons)

    def test_recovered_outside_xml_fails(self) -> None:
        bad = (
            "## Objective\njob\n\n## Why\n"
            + NA_WHY
            + "\n\n## Recovered context\n- Fedora KDE\n\n"
            "## Constraints\nn/a\n\n## Scope\nn/a\n\n## Non-goals\nn/a\n\n"
            "## Evidence\nn/a\n\n## Output\nn/a\n\n## Assumptions\nn/a\n\n"
            "## Chassis\ncommissioned-analyst — fallback"
        )
        self.assertIn("recovered text outside XML", check_shape(bad).reasons)

    def test_ritual_fails(self) -> None:
        prompt = _render("fix the sort")
        poisoned = prompt + "\n\nthink step by step"
        self.assertIn("reasoning ritual", check_shape(poisoned).reasons)

    def test_why_na_passes(self) -> None:
        prompt = _render("rename the helper")
        self.assertIn(NA_WHY, prompt)
        self.assertTrue(check_shape(prompt).ok)

    def test_ae1_environment_in_recovered(self) -> None:
        prompt = _render(
            "what's the closest thing to winmerge?",
            "User: I only use Fedora KDE.",
        )
        self.assertIn("<recovered>", prompt)
        self.assertIn("Fedora", prompt)
        self.assertTrue(check_shape(prompt).ok, check_shape(prompt).reasons)

    def test_ae2_linear_job_has_no_class(self) -> None:
        prompt = _render("rename the helper module")
        self.assertNotRegex(prompt, r"(?m)^\s*class ")
        self.assertNotRegex(prompt, r"(?m)^\s*def ")
        self.assertNotRegex(prompt, r"(?m)^\s*if .+")
        self.assertNotRegex(prompt, r"(?m)^\s*elif ")

    def test_self_handhold_lands_under_evidence(self) -> None:
        prompt = _render(
            "stop waiting for me, connect the dots",
            "Pending task: finish the login button.",
        )
        evidence = prompt.split("## Evidence", 1)[1].split("## Output", 1)[0]
        self.assertIn("observable check", evidence.lower())
        self.assertNotIn("## Verify", prompt)

    def test_empty_target_omits_family_knobs(self) -> None:
        decision = route("rename the helper", executor="fork")
        contract = compile_contract(
            "rename the helper", decision=decision, executor="fork"
        )
        prompt, hints = render(contract)
        self.assertNotIn("target_model", hints)
        self.assertNotIn("effort", hints)
        self.assertNotIn("verbosity", hints)
        lowered = prompt.lower()
        self.assertNotIn("claude-fable", lowered)
        self.assertNotIn("gpt-5", lowered)
        self.assertNotIn("thinking_level", lowered)

    def test_inspector_compiled_arm_is_shaped(self) -> None:
        review = review_case(
            {
                "id": "shape-smoke",
                "pattern": "fragment",
                "message": "what's the closest thing to winmerge?",
                "session_context": "User: I only use Fedora KDE.",
                "must_survive": ["Fedora"],
                "must_not_invent": ["rewrite the homepage"],
            }
        )
        self.assertFalse(
            any(item.startswith("shape:") for item in review.compiled.missing)
        )
        self.assertGreater(review.compiled.score, 0)


if __name__ == "__main__":
    unittest.main()
