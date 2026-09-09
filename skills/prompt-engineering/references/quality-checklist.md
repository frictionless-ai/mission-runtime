# Prompt quality checklist

Run before returning a generated or audited prompt.

## Must pass

- The goal is specific and the done state is testable.
- Context is relevant, not a dump.
- Source or user data is separated from instructions.
- Constraints are concrete and enforceable.
- Output format is explicit when a consumer will parse it.
- Examples appear only when they improve consistency.
- Verification exists when the outcome matters.
- Failure and uncertainty behavior is defined for factual, risky, or
  incomplete tasks.
- Destructive actions are gated.
- Unsupported assumptions are not presented as facts.
- Missing project facts are marked unknown and assigned to inspection.
- Type and evidence ceiling (C0 / C1 / C2) were classified first.
- Specificity does not exceed evidence.
- The prompt is no larger than the task and the eval evidence justify.

## System or developer prompts

- Starts from a platform-default or no-custom-prompt baseline.
- Holds durable cross-task behavior, not current-task data.
- Separates advisory rules from deterministic controls (permissions,
  schemas, hooks, validators).
- States each instruction once and resolves hierarchy conflicts.
- Has baseline, minimal, and candidate variants for important cases.
- Accepts a shorter or blank custom prompt when it performs better.

## Coding-agent prompts

- C0 stays discovery-first.
- C1 labels implementation theories as hypotheses.
- C2 uses project specifics only when verified.
- Stack and tooling are discovered from repo evidence.
- Subagents appear only when the work is large, parallel, or
  review-heavy.
- Live verification is preferred over asking the user to test what the
  agent can test.
- Done is explicit. The final report is terse unless a rigid structure
  is required.

## Image or video prompts

- Describe a coherent visual result, not a keyword pile.
- Supplied references have explicit roles.
- Edits distinguish change from preservation.
- Exact visible text is quoted.
- Tool parameters stay outside visual prose when a structured argument
  exists.

## Prompt debt

Delete or rewrite a rule that is generic steering with no measurable
purpose, that was added for an old executor and no longer helps, that
conflicts with another rule, or that duplicates a tool, schema, or
permission already in force.
