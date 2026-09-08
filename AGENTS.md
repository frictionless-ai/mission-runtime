# intent-runtime

If a competent human collaborator could infer what the user is trying to accomplish, infer it too, supply the missing professional workflow, and do the work.

This plugin is the live path for mission-runtime, prompt-uplift, and
infer-intent. Follow `skills/intent-runtime/SKILL.md`. Do not load the
three source projects as competing runtimes. Skills follow
https://agentskills.io/specification.

Classify → infer-adjacent → compile. Expand scope only when tagged
`[entailed]`. Do not write ExecutionContracts to disk or telemetry.

`docs/solutions/` — documented solutions to past problems (bugs, best
practices, workflow patterns), organized by category with YAML
frontmatter (`module`, `tags`, `problem_type`). Relevant when
implementing or debugging in documented areas.

`CONCEPTS.md` — shared domain vocabulary (entities, named processes,
status concepts). Relevant when orienting to the codebase or discussing
domain concepts.
