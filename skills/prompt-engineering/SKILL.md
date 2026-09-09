---
name: prompt-engineering
description: >
  Creates, audits, and rewrites prompts as the deliverable: system
  prompts, coding-agent briefs, review rubrics, image prompts, and
  eval cases. Invoke as /prompt-engineering. Use when the user says
  "write a system prompt", "audit this prompt", "make this prompt
  better", "prompt eval", "code review prompt", "image prompt",
  "rewrite this as a prompt", or "minimum effective prompt". Do not
  use for ordinary task execution (that is the automatic runtime) or
  for showing an execution spec aimed at a named downstream target
  (that is /prompt-optimizer).
disable-model-invocation: true
argument-hint: "<prompt-to-author-or-audit>"
arguments:
  - prompt
metadata:
  version: "0.6.0"
---

# Prompt engineering

This is the authoring path. The user wants a prompt (or an audit of
one) as the artifact. It is not the automatic runtime, and it is not
the optimizer's execution-spec compile.

`$prompt` is the request or the draft to improve. If the skill was
invoked with a single blob in `$ARGUMENTS`, that blob is `$prompt`.

## Classify first

Read `references/type-router.md` before writing. Classify the
instruction layer and the evidence ceiling. Do not apply one
mega-template to every request. A blank or shorter prompt is a valid
result when it would perform better.

Read `references/evidence-calibration.md` when the draft would name
files, APIs, commands, or architecture. Specificity must not exceed
evidence.

## Write

A prompt is a lean work contract: goal, relevant context, enforceable
constraints, output shape, and a way to check success. Each rule must
earn its place. Drop stale, vague, or folklore rules.

Preserve the user's intent and language. Do not invent requirements.
Mark unknowns and tell the target agent what to inspect. Separate
durable behavior (system / developer / repo instruction files) from
the current task.

For a reusable prompt the user will paste elsewhere, return the prompt
as the artifact. For an audit, return the improved prompt plus a short
delta: what was added, dropped, inferred, and which type-router row
applied.

## Check

Read `references/quality-checklist.md` before returning. Run
`python3 scripts/make_prompt_eval.py` when the user asked for eval
cases or an ablation starter; it writes a new JSON manifest and
refuses to overwrite.

## Output

1. The finished prompt, or the audited rewrite.
2. A short delta (audit) or a one-line type + evidence-ceiling tag
   (new prompt).
3. Eval-manifest path when one was written.

Do not execute the authored prompt unless the user asks.
