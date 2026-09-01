# intent-runtime

One plugin that does the work of **mission-runtime**, **prompt-uplift**, and
**infer-intent**.

If a competent human collaborator could infer what the user is trying to accomplish, infer it too, supply the missing professional workflow, and do the work.

You keep writing the way you already write. The runtime recovers the job
behind the words, names what nearby systems have to stay consistent, compiles
a standalone execution contract, and either delegates that task or owns the
outcome until a real stopping condition — with evidence.

## What you get from each source

| Source | Still true here |
|---|---|
| infer-intent | Adjacent impact, cohesive scope, partial-implementation risk, fixed tradeoff order |
| prompt-uplift | Hook only marks; bind `continue` / corrections; ExecutionContract; task vs presentation; no raw prompt logs |
| mission-runtime | Operating contract, `.mission/` ledgers, commission → verify → replan, resume / status / telemetry |

Scope grows only when leaving a neighbor out would make the change
inconsistent, unsafe, or fragile. That expansion is tagged `[entailed]`
and shown in the readback.

## Install

**Cursor.** Copy or symlink this repo into [Cursor plugin local](https://cursor.com)
`~/.cursor/plugins/local/intent-runtime`, or add the repo as a project
plugin. Skills live in `skills/`. The marker hook is
`.cursor/hooks.json` → `.cursor/hooks/prompt_uplift_hook.py`.

**Claude Code.**

```
/plugin marketplace add <this-repo>
/plugin install intent-runtime@intent-runtime
```

Optional Claude hook: merge `hooks/settings.example.json` and point it at
`hooks/prompt_uplift_hook.py`.

Python 3 (stdlib only) is required for hooks, evals, and telemetry scripts.

## Say it, get it

| You say | What happens |
|---|---|
| "yeah do that but only fedora" | Task path: infer → compile → dispatch |
| "bro why is this broken" | Task path with bound conversation context |
| "make this reliable" | Mission path: contract, ledgers, loop |
| "resume the mission" | `intent-resume` |
| "mission status" | `intent-status` |
| "stop rewriting my prompts" | Session opt-out; hook stays silent |
| `/mission` `/prompt-uplift` `/infer-intent` | Shims into this runtime |

Silence means continue. A question appears only when evidence cannot decide
and the choice is not safely reversible.

## Test

From the repo root:

```
PYTHONPATH=. python3 -m unittest discover -s evals -v
```

`evals/test_merge_conformance.py` checks classify, entailed expansion, hook
wording, and that the merged skill tree is present. Prompt-uplift invariant
and hook tests ship beside it.

## Layout

```
skills/intent-runtime/     automatic compile + mission loop
                           (session-inference binds dropped constraints)
skills/intent-brief/       underspecified cards
skills/intent-resume/
skills/intent-status/
skills/intent-telemetry/
skills/intent-optimizer/   manual engineered prompt
skills/live-eval/          score the live skill against the corpus
skills/mission/            shim
skills/prompt-uplift/      shim
skills/infer-intent/       shim
agents/                    specialist roster + prompt-engineer
hooks/                     mark-only interceptor + telemetry templates
```

Skills follow [the Agent Skills specification](https://agentskills.io/specification).
`evals/test_skill_spec.py` checks frontmatter keys, name/directory match,
description length, and skill-root file references.
`evals/test_skill_descriptions.py` checks
[optimizing-descriptions](https://agentskills.io/skill-creation/optimizing-descriptions):
imperative "Use this skill when", skip-boundary, and per-skill
train/validation/holdout trigger queries.

Sources were not deleted. This project vendors their load-bearing files
and is the live path.

## Telemetry

Local store: `~/.missionruntime/`. Default: redact prompt text. Off:
`MISSIONRUNTIME_TELEMETRY=off`.
