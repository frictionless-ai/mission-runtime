---
name: infer-intent
description: >
  Use this skill when the user invokes /infer-intent or asks to infer
  implicit intent, adjacent dependencies, or what else has to move with a
  change, even if they do not name infer-adjacent. Hands off to
  intent-runtime. Skip ordinary uses of "infer" that are just debugging.
  Skip acknowledgments.
license: MIT
metadata:
  version: "1.0.0"
---

# Infer intent (shim)

Follow the `intent-runtime` skill in this plugin. Start at infer-adjacent.
Infer-adjacent is not a standalone stop: after filling `inferred_intent.*`,
continue classify → compile → task or mission.

## Eval

Output-quality cases: `evals/evals.json`. Trigger queries:
`evals/trigger-queries.json`. Live grade via the `live-eval` skill.
