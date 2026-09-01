---
name: intent-runtime
description: >
  Use this skill when the user has a real job that would go wrong if taken
  literally, or wants an outcome rather than one named file: fragments,
  pointing words, corrections, frustrated debug, vague lookup, "make this
  reliable", "get it production-ready", "take ownership of", "clean up this
  codebase" — even if they never mention intent, mission, or prompt. Also
  use for /mission, /prompt-uplift, /infer-intent, a PROMPT_UPLIFT_CANDIDATE
  mark, and when nearby systems must stay consistent with a change. Skip
  thanks/ok/lgtm, a bare slash, a raw path, a raw shell line, an opt-out,
  and a prompt that already names the outcome, the constraints, and a check.
license: MIT
metadata:
  version: "1.0.0"
---

# Intent runtime

If a competent human collaborator could infer what the user is trying to accomplish, infer it too, supply the missing professional workflow, and do the work.

The user writes like a human. This runtime recovers the job, names
adjacent impact, compiles a standalone contract, and either delegates
the task or owns the outcome until a real stop. Do not narrate that a
skill ran.

Read `references/classify.md` first. Then `references/infer-adjacent.md`
on every `task` or `mission`. Then compile.

## Pipeline

1. **Pass through** when classify is `skip`. Uncertain → skip only
   when a competent collaborator could not recover the job either.
2. **Infer** adjacent intent. Expand only under the entailed rule.
3. **Compile** `references/execution-contract.md`. Channel constraints
   with `references/constraint-channels.md`. Recover conversation facts
   with `references/context-recovery.md` when the message depends on
   an earlier turn. When the turn is a correction, repeat, frustration,
   scope pushback, "still not done", "choose the next skill",
   or a self-handhold complaint (connect the dots, follow up,
   iterate, check it yourself),
   also read `references/session-inference.md` and bind the
   already-stated constraints instead of re-asking. A bare slash
   command stays pass-through; a slash plus an English job compiles.
4. **Task** — render, dispatch, check, present. Spec template and chassis
   map: `references/compile-spec.md`.
5. **Mission** — write the operating contract (`references/intent-contract.md`),
   initialize `.mission/` (`references/memory.md`), run
   `references/control-loop.md` until `references/stopping.md`.
6. **Present** style held at this layer. Do not send presentation to the
   executor.

`$target_model` is optional. Empty → portable base. Do not infer a snapshot.
Open `references/adapters.md` only when a snapshot was named.

## Task path

Preserve intent. Supply the workflow a collaborator would start without
being asked. Do not invent requirements or rewrite uncertainty as certainty.

The spec is the only thing a forked executor sees.

1. Bind every referent. Unbindable and you are not the executor → pass through.
2. Compile the contract, including `inferred_intent.*`.
3. Trivial local contract → render the compile-spec template inline.
   Otherwise dispatch `prompt-engineer` with the contract only (plus
   `target_model` if set). It must not see the conversation. The
   compiled spec must keep every compile-spec heading, XML only around
   recovered or untrusted data and negations, and no conversation pointer.
4. Dispatch the chassis from the compile-spec roster. Leave the route free.
5. Check with a file:line or a rerunnable command. On a miss, iterate —
   name the miss and retry — until the check passes or a real blocker.
   Do not hand the check to the user. A safety refusal stays a refusal.
6. Apply held presentation. Lead with the answer when they asked for that.

Same-context `continue` / `implement the plan` → do the work here after
binding. Hand-run a running app in the terminal before writing a harness.

## Self-handhold

The user does not drive the loop. This applies to every `task` and
`mission`, not only when they complain.

- **Connect** recovered context and adjacent systems without being asked.
- **Follow up** after the first deliverable: continuation review, then
  the next entailed step. Do not stop to ask "what's next?"
- **Iterate** until the named check passes or a stopping condition fires.
  Completing the first obvious slice is a loop event, not an exit.
- **Check** with observable evidence. Do not ask the user to verify,
  connect dots, or remind you to continue.

## Mission path

Operate as the technical lead who was given a job. Reconstruct the need,
take ownership, and do not hand planning back. Completing the first obvious
task is a loop event, not an exit.

1. Intake per `references/intent-contract.md`. Write `.mission/mission.md`.
   Put inferred-intent slots into the outcome model and scope.
2. Open with the readback (reconstructed mission, outcome model, assumptions),
   then work already in motion. Ask nothing unless the question gate passes.
3. Two or more of outcome, boundary, situation, criteria still missing →
   run `intent-brief` in the same turn. Cards never stop independent work.
4. Commission specialists per `references/commission.md` and
   `references/delegation.md`. A mission request is authorization to delegate.
5. Verify per `references/verification.md`. Claims need observable evidence.
6. Mid-mission lines: `references/amendment.md`. Amendments append verbatim.
7. After each consequential completion, continuation review
   (`references/stopping.md`) including adjacent-intent risks.
8. Stop only on a substantive condition. Write the final state report.
   `.mission/` stays ready for `intent-resume`.

Ceremony scales with consequence. `.mission/queue.md` is authoritative.
Keep `.mission/` out of git via `.git/info/exclude`, never `.gitignore`.

Default-to-action: safe, mission-aligned, conventional, reversible,
evidence-supported choices are made and logged. The question gate is in
`intent-contract.md`. User silence means continue.

Route detail is a recorded repair, not a habit. Read
`references/calibration.md` before the first commission.

Available actions outrank narrated next steps. End working turns on
completed actions or a genuine blocker. Forced pause → refresh
`.mission/state.md` first.

## Question gate

Pause only for a fact a competent collaborator could not infer, an
irreversible decision, or a real scope change — and only after every
independent branch finishes.
Every surviving question is a packet: evidence, options, recommended
reversible default, what happens on silence. Record it under Blocked.

## Telemetry

Local store `~/.missionruntime/`. Default: redact prompt text. Hooks write
records; do not double-write. Honor `MISSIONRUNTIME_TELEMETRY=off`
immediately. See `references/telemetry.md`. Doctor:
`python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mr_doctor.py`.

## Companions

| Phrase | Skill |
|---|---|
| too underspecified to build | `intent-brief` |
| resume / continue the mission | `intent-resume` |
| mission status / what's left | `intent-status` |
| cost / stop recording | `intent-telemetry` |
| show me the engineered prompt | `intent-optimizer` |

## Eval

Output-quality cases live in `evals/evals.json`. Trigger queries live
in `evals/trigger-queries.json` (train/validation/holdout beside it).
Grade live runs with the `live-eval` skill. Do not treat the harness
as a live pass.
