---
name: intent-runtime
last_updated: 2026-08-31
---

# intent-runtime Strategy

## Target problem

Three overlapping runtimes made the agent pick one pipeline and drop the
others: recover adjacent intent, compile a conversational message, or own
a long-horizon outcome.

## Approach

If a competent human collaborator could infer what the user is trying
to accomplish, infer it too, supply the missing professional workflow,
and do the work. One classify → infer → compile core. Task path
delegates. Mission path writes ledgers and loops. Scope grows only
when tagged `[entailed]`. Skill descriptions follow
https://agentskills.io/skill-creation/optimizing-descriptions.

## Not working on

- Teaching users to write better prompts
- Telemetry that leaves the machine
- Replacing the source git histories in place
