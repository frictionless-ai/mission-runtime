---
name: mission
description: >
  Use this skill when the user invokes the legacy mission command —
  /mission or "start a mission" — even if they do not name intent-runtime.
  Hands off to the intent-runtime mission path. Skip mission status,
  resume, and recording questions; those are companion skills. Skip
  outcome-shaped jobs that never invoked the mission command.
license: MIT
metadata:
  version: "1.0.0"
---

# Mission (shim)

Follow the `intent-runtime` skill in this plugin on the mission path.
Do not use the pre-merge mission-only loop as a separate product.

## Eval

Output-quality cases: `evals/evals.json`. Trigger queries:
`evals/trigger-queries.json`. Live grade via the `live-eval` skill.
