---
name: prompt-uplift
description: >
  Use this skill when the user invokes the legacy prompt-uplift path —
  /prompt-uplift or a PROMPT_UPLIFT_CANDIDATE mark — even if they do not
  name intent-runtime. Hands off to intent-runtime. Skip ordinary jobs
  that never invoked that legacy path. Do not infer a target snapshot.
license: MIT
metadata:
  version: "1.0.0"
---

# Prompt uplift (shim)

Follow the `intent-runtime` skill in this plugin. Pass any named target
model through unchanged. Do not infer a snapshot.

## Eval

Output-quality cases: `evals/evals.json`. Trigger queries:
`evals/trigger-queries.json`. Live grade via the `live-eval` skill.
