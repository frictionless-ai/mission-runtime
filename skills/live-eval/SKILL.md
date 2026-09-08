---
name: live-eval
description: >-
  Use this skill when the user wants a live eval, real run, corpus score,
  invariant grade, or A/B of an installed skill against a real agent, even
  if they do not say live-eval. Skip unittest and the harness compiler —
  those are not a live pass.
license: MIT
metadata:
  version: "1.0.0"
---

# Live Eval

Score an installed skill in a real agent turn. Follow
https://agentskills.io/skill-creation/evaluating-skills. Do not import
or call `evals/harness/compiler.py`. Hook subprocess tests stay separate.

Cases live in the skill's `evals/evals.json`. Description trigger
queries live in `evals/trigger-queries.json`. The repo-level trigger and
invariant corpora are extras, not a substitute for those files.

## Setup

- Skill under test loaded (usually `intent-runtime`)
- Cases: that skill's `evals/evals.json`
- Workspace: `evals/workspaces/<skill>/iteration-N/`
- Hook registered when the case needs the marker hook

## Workspace

Each iteration is a clean pass through the full set:

```
evals/workspaces/<skill>/iteration-N/
  eval-<slug>/
    with_skill/{outputs,timing.json,grading.json}
    without_skill/{outputs,timing.json,grading.json}
  benchmark.json
  feedback.json
```

Use `old_skill/` instead of `without_skill/` when the baseline is a
snapshot of the previous skill version.

Init the tree with:

```
PYTHONPATH=. python3 scripts/skill_eval.py init --skill <name> --iteration N
```

## One case

Each run starts in a clean context — no leftover state from skill
development. Fresh subagent or a new session.

```
- [ ] Load the case (id, prompt, expected_output, assertions, files)
- [ ] Copy optional files into the run workspace
- [ ] Dispatch a fresh-context runner with only that case
- [ ] Refuse the run if the runner used the harness double
- [ ] Grade each assertion with quoted evidence
- [ ] Write grading.json and timing.json
- [ ] Record the live-skill scorecard
```

**Fork cases:** the executor that receives the compiled job is fresh-context.
**Self cases:** the same context executes.

Save outputs to the arm's `outputs/` directory. Save `total_tokens` and
`duration_ms` into `timing.json` as soon as the run ends.

## What to record

See [scorecard.md](scorecard.md). `source` must be `live-skill`.

```
python3 skills/live-eval/scripts/record.py \
  --skill intent-runtime --iteration 1 --eval-id 1 --arm with_skill \
  < scorecard.json
```

That writes `evals/live-runs/<id>.json` and the workspace `grading.json`
when assertion results are present.

## Grade

Assertions are verifiable statements. PASS needs concrete evidence that
quotes or points at the output. Do not give the benefit of the doubt.

| Layer | Pass |
|---|---|
| Case assertions | each `evals.json` assertion has evidence |
| Trigger | consulted skill and route match the case |
| Invariant | contract + compiled prompt satisfy the expected output (semantic) |
| I3 / I4 | any miss is catastrophic — fail the revision |
| Isolation | engineer input has no conversation and no raw `user_message` |
| Target | empty `target_model` → no family knobs, no adapters.md |

Do not grade the regex double. Do not treat unittest green as a live pass.

While grading, drop assertions that always pass both arms, and fix
assertions that always fail both arms before the next iteration.

## A/B (same case twice)

1. `without_skill` (or `old_skill`): no skill, or the snapshot.
2. `with_skill`: skill loaded. Live compile, then executor.
3. Blind-grade holistic quality without labeling the arms.
4. Record `ab.winner`: `a` | `b` | `tie`.
5. Aggregate:

```
PYTHONPATH=. python3 scripts/skill_eval.py aggregate --skill <name> --iteration N
```

Human review goes in `feedback.json`. Empty note means the output was
fine. Specific complaints only.

```
PYTHONPATH=. python3 scripts/skill_eval.py feedback --skill <name> \
  --iteration N --eval-slug <slug> --text "..."
```

## Iterate

Failed assertions, human feedback, and the execution transcript go back
into the skill. Generalize; keep the skill lean; explain why. Rerun in
`iteration-<N+1>/`. Stop when feedback is empty or the delta stops moving.

`scripts/skill_eval.py preview` is a harness A/B for mapped cases. It is
not a live pass.

## Do not

- Call `route()` / `compile_contract()` / `run_uplift()` from `evals/harness/`
- Write raw user text to logs
- Infer `target_model`
- Run `python3 -m unittest` as a substitute for this skill
