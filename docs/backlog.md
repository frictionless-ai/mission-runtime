# Backlog

Small, independently-optional fixes surfaced by review, not yet worth their
own plan. Each was scored for priority by a dedicated review pass before
being logged here — see `ce-brainstorm` session, 2026-09-07.

## Fix the blind-grader / must_not_invent collision

**Priority 3/10 · Effort S (~30 min)**

`grade_case()` in `scripts/run_hosted_runner.py` never passes `session_context`
to the LLM grader, so a reply that truthfully restates an already-established
fact can get penalized as "inventing" a forbidden action. Confirmed in 1 of 32
graded slots (fixture `ar-no-commit-drift`), and self-cancelling — it favored
the compiled arm once and the raw arm once, so it does not move the dashboard's
overall verdict.

Fix: pass `session_context` into `GRADER_TEMPLATE` with an instruction not to
penalize truthful acknowledgment of context already stated, and/or reword
`ar-no-commit-drift`'s `must_not_invent` list to name a forbidden *new* claim
distinct from the already-true fact.

## Finish the full-corpus mining sweep

**Priority 4/10 · Effort S (no code change, ~1.5-4h wall-clock)**

Current wasted-turn ranking in `evals/session-patterns/archive-waste.json`
comes from a 16-session sample across five small platforms. The four large
platforms (cursor, chatgpt, claude_code, codex — ~85x more data) were never
swept; a prior full-corpus attempt saturated the box and was killed.

`scripts/mine_intent_gaps.py` already streams per-file and accepts
`--platforms`/`--out`, so no code change is needed — just invoke it once per
large platform sequentially (`--platforms cursor`, then `chatgpt`, etc.) and
merge the `by_platform` sections, bounding worst-case loss to one platform if
interrupted. The qualitative finding (git/scope constraints dominate wasted
turns) already has enough margin over the tail that no near-term decision
depends on the exact rank order; the bottom two labels (`scope:leave-rest`
n=2, `ask:stop-asking` n=1) are near-certain to reorder with more data, and
even the top four are separated by only 1.5-5% at n=37-130 events.

## Vendor-dialect / named-target adapter follow-up

**Priority 2/10 · Not scheduled**

`references/models/google.md` notes Gemini's docs want one delimiter, not the
shipped Markdown+XML hybrid. No code path branches on `target_model` today —
`evals/harness/compiler.py::render()` emits the same skeleton regardless, and
`target_model` is `None` in normal operation (opt-in only, nothing
auto-populates it). Building an adapter now would be speculative
future-proofing against a call path nothing exercises. Revisit only if
`target_model="gemini*"` shows up in real usage.

The referenced citation file `docs/research/prompt-engineering-sources-2026.md`
was never created — not "restored," despite the plan's wording.

## Self-handhold trigger vocabulary

**Priority 3/10 · Not scheduled**

`SELF_HANDHOLD_PATTERN` in `hooks/session_signals.py` is deliberately narrow
(by design, per its own comment, to avoid flooding the archive with false
positives) and misses plausible paraphrases: "why do I always have to tell you
to verify this," "i shouldn't have to remind you to check your own work,"
"can you just handle this without me babysitting," "i keep having to spell out
the next step," "you always make me tell you when something is broken" — none
of "babysit," "remind," "spell out," or "walk you through" are covered. The
mechanism itself (signal → `compile_contract()` loop-ownership injection →
3 passing fixtures) is solid; this is vocabulary tuning, not a missing
feature. Fold into normal signal-pattern maintenance rather than a dedicated
pass — re-validate against the archive for new false positives when touched.
