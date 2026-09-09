# Prompt-engineering sources (2026+)

Inventory of sources actually used to write `references/models/` and the
prompt-runtime compile rules. Fetched 2026-08-13. Recency labels:

- **2026-dated** — page or product dated 2026
- **undated-but-current** — living official docs that name current 2026 models
- **2025-dated, still cited** — older first-party posts still linked from current docs
- **older-than-2026** — not used as compile-time evidence
- **unreachable** — fetch failed

Claim-audit corrections carried into the model files:

- MAST task-spec vs role-spec ratio is version-dependent (arXiv ~22×, NeurIPS ~8×).
- C4BP “30%” is response quality on complex multidocument inputs, not general instruction-following.
- Persona-null (Pei) is factual QA accuracy only; a one-sentence role for tone remains valid.

## Anthropic / Claude

| URL | Recency | Used for |
|---|---|---|
| https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices | undated-but-current | Shared Claude core; context-first/ask-last; 30% scoping |
| https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview | undated-but-current | Eval-before-prompt-engineering |
| https://platform.claude.com/docs/en/test-and-evaluate/develop-tests | undated-but-current | Volume evals; LLM-as-judge rubric |
| https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/increase-consistency | undated-but-current | Structured Outputs over prompt JSON |
| https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5 | 2026-dated | Literal IF; effort vs under-thinking; coverage-not-filter |
| https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5 | 2026-dated | Strip verification scaffolding; cap delegation |
| https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-fable-5 | 2026-dated | Explicit long-run verify; fresh-context verifier; intent/why |
| https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview | undated-but-current | Progressive disclosure; description ≤1024 |
| https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices | undated-but-current | SKILL.md <500 lines; third-person description |
| https://code.claude.com/docs/en/skills | undated-but-current | `when_to_use` + 1,536 listing cap; `context: fork` loses history; arguments |
| https://platform.claude.com/cookbook/ | 2026-dated index | Pointers only; notebooks not executed |
| https://github.com/anthropics/skills | undated-but-current | Official example layout |
| https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents | 2025-dated, still cited | Context rot; JIT via paths |
| https://www.anthropic.com/engineering/multi-agent-research-system | 2025-dated, still cited | Self-contained briefs; 15× token cost; coding is a weak parallel fit |
| https://agentskills.io/specification | undated-but-current | Open skill format |

## OpenAI

| URL | Recency | Used for |
|---|---|---|
| https://developers.openai.com/api/docs/guides/prompting | undated-but-current | Versioned prompts; system vs user |
| https://developers.openai.com/api/docs/guides/prompt-engineering | undated-but-current | Reasoning models vs GPT how-to |
| https://developers.openai.com/api/docs/guides/prompt-guidance | undated-but-current (full fetch timed out; official snippets used) | Lean prompts; effort knobs |
| https://developers.openai.com/api/docs/guides/agents/define-agents | undated-but-current (full fetch timed out; official snippets used) | Split only for tools/approvals/output |
| https://developers.openai.com/api/docs/guides/agents/orchestration | undated-but-current | Handoff vs asTool |
| https://learn.chatgpt.com/docs/agent-configuration/agents-md | undated-but-current | Codex instruction chain |
| https://developers.openai.com/codex/guides/agents-md | undated-but-current | 32 KiB; later file wins |
| https://developers.openai.com/codex/learn/best-practices | undated-but-current | Add a rule only after a repeated miss |

## Google / Gemini

| URL | Recency | Used for |
|---|---|---|
| https://ai.google.dev/gemini-api/docs/prompting-strategies | undated-but-current | Direct/structured; context-first; no visible CoT |
| https://ai.google.dev/gemini-api/docs/interactions/whats-new-gemini-3.5 | undated-but-current | `thinking_level`; do not change sampling |
| https://ai.google.dev/gemini-api/docs/thinking | undated-but-current | Thinking is internal |
| https://ai.google.dev/gemini-api/docs/gemini-3 | older-for-compile (deprecated in favor of 3.5 Flash guide) | Not used |

## Other providers

| URL | Recency | Used for |
|---|---|---|
| https://docs.mistral.ai/studio-api/conversations/chat-completion/prompting | undated-but-current | One-line identity; decision trees |
| https://docs.mistral.ai/capabilities/reasoning | undated-but-current | `reasoning_effort`; Magistral deprecated |
| https://api-docs.deepseek.com/ | 2026-dated | V4 model ids |
| https://api-docs.deepseek.com/guides/thinking_mode | undated-but-current | Thinking is a parameter |
| https://api-docs.deepseek.com/guides/json_mode | undated-but-current | Flag + the word “json” + example |
| https://docs.x.ai/developers/grok-4-6 | 2026-dated | Grok 4.6; reasoning always on |
| https://docs.x.ai/developers/model-capabilities/text/reasoning | undated-but-current | Effort knob; multi-agent effort = agent count |
| https://docs.x.ai/developers/advanced-api-usage/prompt-caching/best-practices | undated-but-current | Front-load static prefix |
| https://developer.meta.com/ai/docs/model-cards-and-prompt-formats/llama4/ | older-than-2026 (2025-04) | Format tokens only; vintage-flagged |
| https://docs.cohere.com/v2/docs/building-a-chatbot-with-cohere | 2026-dated | Task and Context then Style Guide |
| https://docs.cohere.com/docs/command-a-plus | 2026-dated | `command-a-plus-05-2026` |
| https://qwen.readthedocs.io/en/latest/getting_started/concepts.html | undated-but-current | No default system; thinking tokens |
| https://qwen.readthedocs.io/en/latest/getting_started/quickstart.html | undated-but-current | `/think` `/no_think`; sampling as host config |
| https://learn.microsoft.com/en-us/agent-framework/agents/skills | 2026-dated | Skills progressive disclosure |

## Cross-cutting / model-agnostic

| URL | Recency | Used for |
|---|---|---|
| https://agents.md/ | undated-but-current | Nested files; closest wins; user chat overrides |
| https://cursor.com/blog/agent-best-practices | undated-but-current | Plan first; add rules after a miss; new chat when looping |
| https://launchdarkly.com/blog/prompt-engineering-best-practices/ | older-than-2026 (2025-10-30) | Negative control — not used |
| https://github.com/alishafique3/LLM-Prompt-Engineering-Techniques-and-Best-Practices | older-than-2026 (last commit 2024-07-15) | Excluded |
| https://github.com/severity1/claude-code-prompt-improver | 2026-09-08 snapshot | Research-first grounded questions; vendored at `docs/research/upstream/claude-code-prompt-improver/` |
| https://github.com/Apeironics/prompt-refine-skill | 2026-09-08 snapshot | Intervention scale; extra family overlays into `references/models/others.md` |
| https://github.com/Spielewoy/autoprompt-skill | 2026-09-08 snapshot (docs/contracts only) | Useful-first / independent-review doctrine; not installed as a second orchestrator |
| https://github.com/Majkey25/prompt-engineering-skill | 2026-09-08 snapshot | Type router, C0/C1/C2 ceiling, quality checklist, `scripts/make_prompt_eval.py` |
| https://github.com/Hashaam101/prompt-optimizer | 2026-09-08 snapshot (no license file) | Silent-execute vs show-the-prompt; decompose / structure / diagnostic depth |

## What was not encoded

Ritual “think step by step”, ALL-CAPS intensity, huge personas, CrewAI
role/goal/backstory, always-on verifier subagents, Magical temperature 0
on Gemini 3.x, Magistral think-tag prompting.
