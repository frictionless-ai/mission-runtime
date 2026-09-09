# Infer adjacent intent

If a competent human collaborator could infer what the user is trying
to accomplish, infer it too, then name the nearby systems that have to
move with it.

Run this on every `task` and `mission` turn, before compile. Do not run it
on `skip`.

The request is a signal about nearby systems, not only the named file.
Prefer a cohesive root-cause fix over an isolated patch. Prefer
non-destructive, recoverable workflows and explicit feedback.

## Tradeoff order

When goals conflict, resolve in this order. Do not invert it.

1. user safety and security
2. data integrity
3. intent clarity and workflow continuity
4. performance
5. polish

## Checklist

- Which nearby systems should evolve together?
- What would feel inconsistent or fragile after this change?
- What behavior would users naturally expect next?
- What edge case would a senior reviewer call out immediately?

## Expansion rule

Name adjacent impact every time. Expand into adjacent work only when
leaving it out would make the change inconsistent, unsafe, or fragile.
Tag that expansion `[entailed]` and surface it in the readback.

Do not invent extra product. Do not silently broaden scope because the
adjacent work would be nicer. prompt-uplift's invariance still holds:
intent, authority, and answer-vs-action do not flip.

If only the named slice is implemented, write the partial-implementation
risk explicitly.

## Output slots

Fill these on the ExecutionContract (see `execution-contract.md`):

```
inferred_intent.direct_ask
inferred_intent.adjacent_impact
inferred_intent.recommended_cohesive_scope
inferred_intent.risks_if_partial
inferred_intent.expansion          # none | entailed
```
