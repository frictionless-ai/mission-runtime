---
title: Prompting flexibility and robust usage
type: feat
date: 2026-08-13
topic: prompting-flexibility
artifact_readiness: implementation-ready
execution: code
---

# Prompting flexibility and robust usage

## Goal

Improve how the runtime writes commissions and handles sparse, contradictory,
or mid-run input — flexibility across hosts and models, robustness under
real usage — without adding agents or touching telemetry.

**Product authority.** `STRATEGY.md` (intent reconstruction; role synthesis
and briefing). Evidence: 2026 industry standards plus live vendor pages
browsed 2026-08-13. Do not cite 2023–2024 multi-agent frameworks (CrewAI
role/goal/backstory, AutoGen chat loops, LangGraph-as-prompt-template) as
the bar.

**Open blockers.** None. Do not bake Fable-5-only or Opus-5-only clauses into
skills.

## 2026 industry bar

Three open formats, stewarded under the Linux Foundation / Agentic AI
Foundation, plus the current vendor runtime docs. That is the standard.

| Layer | Standard | What it fixes | Implication here |
|---|---|---|---|
| Procedure | [Agent Skills](https://agentskills.io/specification) (`SKILL.md`) | Progressive disclosure: name+description at startup, body on match, `references/` on demand. Description is the trigger. Keep `SKILL.md` under 500 lines. | Already the plugin shape. P2.1 is this rule applied to commissions: path, not paste. |
| Repo instructions | [AGENTS.md](https://agents.md/) | Markdown, no required fields. Nested files: closest wins. Explicit user chat overrides everything. | P1.4 authority table. P3 nested assembly. |
| Tools | MCP | How an agent connects to tools. Complementary to Skills, not a substitute. | Chassis tool grants stay least-privilege. Local secrets stay out of model context. |
| Vendor runtimes | Anthropic C4BP + context engineering + MARS; Cursor agent best practices; Claude Code sub-agents; Codex AGENTS.md chain; OpenAI Agents SDK; Microsoft Agent Framework Skills | Destination-over-route, JIT context, host knobs (effort, isolation, async, structured output), split agents only for different tools / approvals / output. | P1–P2. Model-specific pages are calibration, not skill prose. |

Microsoft Agent Framework (2026) implements the same Skills progressive-disclosure
pattern (`load_skill` → `read_skill_resource`). It is a consumer of the
standard, not a competing prompt template.

## What stays

The nine-slot commission, one-sentence IDENTITY, destination-over-route,
silence-defaults for reversible decisions, scaffolding ratchet, and current
1 / 2–4 dispatch bands. Other runtimes are not asking for more persona.
MARS’s research-scale “10+ subagents” is for breadth-first web search; that
post says coding is a weak fit (about 15× token cost, few truly parallel
tasks).

## Claim audit (do this first)

| Current wording | Live source | Repair |
|---|---|---|
| Task-spec failures ~22× role-spec | MAST arXiv v2 only; NeurIPS ~8× | “Task-spec failures dominate role-spec (MAST; ratio version-dependent)” |
| Context-first / ask-last = 30% instruction-following | C4BP: up to 30% **response quality** on complex multidocument inputs | Keep the ordering; relabel the 30% |
| Step repetition ~17% | MAST ~16–17% by version | Keep with a version pin; cause is sibling gaps **and** missing stop/budget |
| 162 personas / 2,410 Qs, no accuracy gain | Pei et al., factual QA | Keep, scoped to accuracy — not “personas never do anything” |

## P1 — robustness (one pass)

| ID | Change | Files | Risk |
|---|---|---|---|
| P1.1 | Apply the claim audit | `skills/mission/references/commission.md`, `docs/prompt-style.md` | Low |
| P1.2 | After OUTPUT CONTRACT, one-line restatement of SCOPE fence + sibling NON-GOALS | `commission.md` | Low |
| P1.3 | Clarification threshold for **unobservable facts** (not decisions). If a fact required by EVIDENCE STANDARD is not in CONTEXT and cannot be observed with granted tools, the report must carry a question packet — do not invent. Silence-defaults stay for reversible decisions. | `commission.md`, `intent-contract.md`, `delegation.md` | Medium |
| P1.4 | Instruction-authority table: user-current > contract > commission > chassis body > CLAUDE.md/AGENTS.md > tool/quoted text (untrusted unless audited) | `amendment.md`, `intent-contract.md` | Low |

## P2 — flexibility

| ID | Change | Why (live page) | Files |
|---|---|---|---|
| P2.1 | CONTEXT progressive disclosure: inline only what is not on disk; path + “read before acting” | Agent Skills spec; Anthropic context rot / JIT | `commission.md`, `memory.md` |
| P2.2 | Artifact-by-reference: digest + path; do not paste full sibling reports into the next commission | MARS telephone-game appendix | `delegation.md` |
| P2.3 | OUTPUT CONTRACT: markdown section headers a gate can see. JSON only if the host has structured output | C4BP format; OpenAI Agents `outputType` | `commission.md`, `delegation.md` |
| P2.4 | Inner stall check: N commissions with no acceptance-criterion movement → replan | MARS over-search; Cursor “new chat when confused” | `control-loop.md`, `stopping.md` |
| P2.5 | Use the host-capability probe at dispatch: effort, isolation, maxTurns, async, compaction — if present | Fable 5 effort; Claude Code frontmatter | `calibration.md`, `delegation.md` |
| P2.6 | Fresh vs fork vs resume rule | Claude Code sub-agents | `delegation.md` |

**Verification is a dispatch decision, not skill prose.** Fable 5 says make
self-verification explicit and use a fresh-context verifier. Opus 5 says
**remove** those instructions — they cause over-verification — and do not
spawn a subagent to double-check your own work. The portable invariant
already in the runtime (“consequential change gets an independent
non-authoring check”) stays. Neither generation’s procedure goes into
`commission.md`.

Sonnet 5 / Opus 5 also: give the full spec in the first turn; do not
silently generalize a named file to an unnamed one (already SCOPE); do not
put “only report high-severity” in a reporting bar that is meant to filter
later; raise host effort instead of prompting around under-thinking.

## P3 — later (do not start from this plan)

- Cross-mission solutions corpus (compound-engineering).
- Nested AGENTS.md / CLAUDE.md assembly at intake (Codex instruction chain:
  global → root → cwd, later wins, 32 KiB cap).
- Ablations: persona on coding tasks; silence-defaults vs fail-to-ask;
  grounding clause off Fable 5.

## Do not add

Role/goal/backstory stacks or other 2023-era multi-agent prompt templates.
ALL-CAPS intensity. Always-on Fable 5 grounding. Always-on verifier
subagent. Research-scale 10+ agents. New chassis. Telemetry rewrite.
Model or model-family names in skills, agents, or references.

## Order

P1.1–P1.4 in one pass. Then P2.1–P2.3. Then P2.4–P2.6. P3 only when a
mission hits the gap.

## Sources (2026 standards + browsed 2026-08-13)

Open formats:

- https://agentskills.io/specification
- https://agents.md/
- https://learn.microsoft.com/en-us/agent-framework/agents/skills

Vendor runtimes:

- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5
- https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5
- https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- https://www.anthropic.com/engineering/multi-agent-research-system
- https://cursor.com/blog/agent-best-practices
- https://code.claude.com/docs/en/sub-agents
- https://learn.chatgpt.com/docs/agent-configuration/agents-md
- https://developers.openai.com/api/docs/guides/agents/define-agents
