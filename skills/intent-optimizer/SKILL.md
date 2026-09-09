---
name: intent-optimizer
description: >
  Use this skill when the user wants to see or debug the engineered
  prompt itself — compare targets, inspect a rewrite — without running
  the automatic runtime, even if they say "show me the prompt" instead
  of optimizer. Manual only. Skip when they want the job done, not the
  spec shown; that is intent-runtime. Do not infer a model snapshot.
license: MIT
metadata:
  version: "0.6.0"
---

# Prompt optimizer

This is the manual path. The user asked to see or debug an engineered
prompt. It is not the automatic runtime, and it is not the host field
that selects which model executes this skill.

`$target` is the optional first token. `$prompt` is the rest. If the
skill was invoked with a single blob in `$ARGUMENTS`, parse it as
follows.

## Parse the target

1. Read the plugin model index at plugin-root `references/models/index.md`.
2. Take the first whitespace-separated token of `$ARGUMENTS`.
3. Normalize and match the index table.
4. On a match: that token is the target; the remainder is the user's
   prompt. Load the family file the table names, plus the plugin
   generic model file at plugin-root `references/models/generic.md`.
5. On no match, or an empty argument, or `generic` / `auto` /
   `default`: use only the generic file. If the first token did not
   match, do **not** strip it — the entire argument string is the
   prompt. Say that the target was unknown and that the generic core
   was used.
6. If the remainder is empty after a matched target, ask for the
   prompt (one line) and stop.

## Compile

Follow the `intent-runtime` skill's compile-spec (and, when the prompt
is a fragment, its context-recovery reference). Apply the family
overlay only as calibration on top of the generic core: effort knobs,
verification policy, output-contract mechanics, context order. Do not
copy a provider manual into the result.

Preserve intent. Do not invent requirements. Do not lengthen a prompt
that is already excellent — return it near-unchanged and say so.

Conversation context that the current message depends on is recovered
the same way as the automatic path. Presentation preferences are
listed separately and are not mixed into the execution spec.

## Output

Return, in this order:

1. The engineered execution spec (the template in compile-spec).
2. Response-style notes held back from the spec, if any.
3. A short delta: what was added, what was dropped, what was inferred,
   and which family file applied (or generic fallback).
4. An offer to execute the spec now via the automatic runtime's
   chassis map. Do not execute unless the user accepts.

If the original prompt was already complete, step 1 may equal the
original plus at most a recovered-context line, and step 3 says
"minimal intervention."

## Eval

Output-quality cases: `evals/evals.json`. Trigger queries:
`evals/trigger-queries.json`. Live grade via the `live-eval` skill.
