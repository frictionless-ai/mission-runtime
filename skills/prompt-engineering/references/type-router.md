# Prompt type router

Classify the target before writing. One mega-template produces
ceremony the job does not need.

## Contents

- [Routing table](#routing-table)
- [Mandatory decisions](#mandatory-decisions)
- [Length](#length)
- [Intervention](#intervention)

## Routing table

| Target | What to fix | What to leave free |
|---|---|---|
| System or developer prompt | Durable cross-task behavior, hierarchy, eval plan | Current-task facts, guessed project structure |
| Coding or repository agent prompt | Outcome, discovery path, evidence of done | Implementation route, stack guesses |
| Repo instruction file | Standing conventions, closest-file-wins | One-off task steps |
| Code review prompt | Issue intent, evidence, risk, verdict shape | Implementation |
| General task prompt | Goal, audience, constraints, output, check | Process theater |
| Research prompt | Question, source bounds, recency, conflict policy | A canned search sequence |
| Extraction or classification | Schema, labels, nulls, edge cases | Personality |
| Image or video prompt | Scene or edit, references, preservation, exact text | Coding-agent contracts |
| Prompt audit | Type row above + the quality checklist | New scope |

A template is a menu. Omit sections that do not earn their place. Do
not fill an empty slot with plausible detail.

## Mandatory decisions

Answer these before writing:

1. Which row in the table is this?
2. What evidence is in hand now (C0 / C1 / C2)?
3. What can the target agent inspect later?
4. What is a hard requirement versus a preference?
5. What can be enforced outside the prompt (tools, schemas, permissions)?
6. What is the smallest prompt that could succeed?
7. How will it be compared to a no-custom-prompt baseline?

## Length

- Tiny one-off: a few lines.
- Normal task: objective, context, constraints, output, check.
- Complex or risky: add process, tool policy, uncertainty, verification.
- Durable system prompt: stable behavior only, then eval and ablate.

A larger prompt is justified by task hardness, a strict output
contract, real risk, or a measured miss — not by a desire to look
complete.

## Intervention

Match the rewrite to the draft:

| Level | When | What to do |
|---|---|---|
| none | Already clear, or text/code to act on as-is | Return it near-unchanged |
| light | Clear but messy | Tidy structure; add no scope |
| normal | Vague but answerable | State assumptions; keep moving |
| strong | Missing a fact that would make the answer wrong or unsafe | Question packet; still sketch the shape |

Prefer delivering over interrogating. A questions-only reply is last
resort.
