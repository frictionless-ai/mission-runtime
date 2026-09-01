---
name: intent-status
description: >
  Use this skill when the user wants a progress or final report on a
  mission — "how's it going", "what's left", "what have you done so far",
  "where are we", "mission status" — even if they do not say status.
  Report from .mission/ ledgers without pausing or replanning. Skip when
  there is no mission, or when they want to resume work or change
  recording rather than read progress.
license: MIT
metadata:
  version: "0.5.0"
---

# Mission Status

Report state from the ledgers; do not stop, replan, or transfer control. A
status request is read-only with respect to the mission.

1. Read `.mission/state.md`, `queue.md`, `roles.md`, and recent
   `verification.md` and `decisions.md` entries. If `.mission/` is absent, say
   there is no active mission (one line) and stop.
2. Produce a declarative report, anchored on the capsule's Reported-through
   timestamp so "since the last report" is a recorded fact, not memory:
   - Mission (one line) and overall position against the outcome model's
     acceptance criteria.
   - Discovered: material findings since the last report.
   - Completed: grouped by theme, with what was verified and how.
   - In progress: current task(s) and what is being validated, including any
     active commission from `roles.md`.
   - Plan changes, amendments, and consequential decisions, each with its
     reason.
   - Risks and unverified assumptions worth the user's attention.
   - Blocked: only genuine blockers — re-present each parked question packet
     as recorded in the queue: the specific need, the recommended default,
     what fires on silence, and everything already completed around it.
   - Next: the upcoming highest-value work.
   Then update Reported-through in the capsule to match.
3. If the mission has reached a stopping condition, deliver the full final
   state report (or failure report) using the template in
   the `intent-runtime` skill's stopping reference instead.
4. Match length to substance: a mid-mission check-in is a dozen tight lines,
   not a document. No disguised permission requests — never end the report
   with "shall I continue?"; if work remains and no blocker exists, the
   report's last line states what is being done next, and the work continues.

## Eval

Output-quality cases: `evals/evals.json`. Trigger queries:
`evals/trigger-queries.json`. Live grade via the `live-eval` skill.
