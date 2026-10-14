---
title: Automatic prompt-engineering skill runtime
type: feat
date: 2026-08-13
topic: prompt-runtime
artifact_readiness: implementation-ready
execution: code
---

# Automatic prompt-engineering skill runtime

## Summary

Rebuild this plugin around its actual purpose: a user writes naturally and
lazily ("bro why is this broken", "yeah do that but just july") and the
system automatically reconstructs a professional execution specification,
delegates it to a subagent, and renders the answer in the user's preferred
style. Mission ceremony (`/mission`, `/mission-resume`, `/mission-brief`)
stops defining the user experience.

This supersedes the scope of
`docs/plans/2026-08-13-001-prompting-flexibility-plan.md` (incremental
commission tightening). The claim-audit corrections from that plan (P1.1)
are carried into the new reference material; the rest is subsumed.

---

## Problem frame

`mission-runtime` drifted into mission management. The intended product is
invisible prompt engineering: recognize when an ordinary message would
benefit from expansion/reconstruction, compile it into a strong task spec
(preserving intent, recovering context from earlier turns, not inventing
requirements), delegate execution, and apply presentation preferences at the
parent layer only.

**Verified mechanism facts (code.claude.com/docs/en/skills, fetched
2026-08-13)** that constrain the design:

- Automatic activation is Claude choosing to invoke a skill from its
  `description` + `when_to_use` (combined listing text truncated at 1,536
  chars). There is no configurable embedding threshold. Trigger quality is
  tuned by editing those fields and measuring.
- `context: fork` runs a skill in a subagent **without conversation
  history**. Therefore the router/compiler skill must run **inline** (it
  needs the conversation to resolve "this", "that", "the thing"), and
  delegation happens via the Task tool with an explicitly compiled spec.
- Named `arguments`, `argument-hint`, `$ARGUMENTS`/`$N` substitution,
  `disable-model-invocation`, `user-invocable`, `model`, `effort`,
  `allowed-tools`, dynamic context injection (`` !`cmd` ``), and
  `${CLAUDE_PLUGIN_ROOT}` (shared plugin files) all exist as documented and
  are the toolbox for the manual optimizer and shared references.
- Skill content persists in context after invocation; bodies must stay
  small, with progressive disclosure into reference files.

**Corpus facts:** `/home/brunner56/boden_wizard_chat_context/` is a
normalized personal archive (UPAR v1, 33k records / 3.49M messages,
2008–2026). Assistant-platform conversations are Hive-partitioned JSONL with
ChatML `messages[]` and `author.role == "self"` marking Boden's own turns.
Assistant-platform pool ≈10,700 conversation records: chatgpt 4,794,
cursor 3,379, perplexity 926, grok 858, claude_code 479, codex 223, plus
small copilot/gemini/deepseek/lmstudio sets — covering both casual-chat and
coding-agent prompt styles. Prompt extraction is mechanical; the analysis
work is clustering and eval-case derivation.

---

## Scope boundaries

**In scope:** new skill bundle in this repo, corpus analysis, 2026+ research
sweep, activation + quality evals, migration assessment for mission skills,
conformance-test updates, architecture doc.

**Out of scope (deferred to follow-up):** renaming the plugin/repo itself;
deleting mission skills outright (they are demoted and isolated first);
non-Claude-Code hosts for the new runtime (templates stay as-is); telemetry
subsystem changes beyond eval reuse.

**Call-outs (defaults chosen; redirect if wrong):**

- Mission skills are **demoted to isolated legacy** (still installable and
  documented as legacy), not deleted, pending the migration assessment in
  U6. Removal is a follow-up decision.
- The ten agents in `agents/` are **kept as the executor pool** — they are
  well-formed chassis; what dies is the mission ceremony above them, not
  the delegation surface.
- Evals run as **bounded real headless runs** (`claude -p`, fresh context):
  ~80–120 activation cases at one run each, 8–12 quality A/B pairs. This
  spends real API budget on this machine.
- The conformance rule "no model names in any skill/agent/reference" must
  be **re-scoped**: model names remain banned in runtime instruction
  surfaces but are permitted in the model-guidance *data* files
  (`references/models/`), because there they are subject matter, not
  executor coupling.

---

## High-level design

```mermaid
flowchart TD
    userMsg[User message] --> disc{Skill discovery via description and when_to_use}
    disc -->|matches| runtime[prompt-runtime skill runs INLINE with conversation visible]
    disc -->|no match| normal[Normal Claude behavior]
    runtime --> compile[Compile execution spec: intent, recovered context, constraints, acceptance criteria]
    compile --> split{Constraint classifier}
    split -->|semantic: scope, quantities, time ranges, environment| spec[Into executor spec]
    split -->|presentational: tone, length, format| style[Held at parent as response style]
    spec --> exec[Task tool delegates to executor subagent from agents/ pool]
    exec --> result[Executor result]
    result --> render[Parent renders result applying response style]
    render --> user2[Final answer]
    manual[/prompt-optimizer target-model prompt/] --> compile
```

Two skills, one shared reference tree, the existing agent pool, and an eval
harness:

- **`skills/prompt-runtime/`** — the automatic path. Model-invocable
  (`user-invocable: false` is *not* set — both parties may invoke), runs
  inline. Body ≤ ~150 lines: recognition guidance, the compile procedure,
  the task-vs-presentation rubric, the delegation contract, the
  render-back rule. Progressive disclosure into
  `references/compile-spec.md` (spec template + worked examples from the
  corpus) and `references/context-recovery.md` (resolving fragments like
  "yeah do that but only fedora" against earlier turns; select, don't dump).
- **`skills/prompt-optimizer/`** — the manual path.
  `disable-model-invocation: true`, `argument-hint: "[target-model] <prompt>"`.
  First token is treated as a target model when it matches the model index;
  otherwise the whole argument string is the prompt (graceful unknown-model
  fallback to family/generic guidance). Produces an engineered prompt
  optimized for the target model; offers to execute it.
- **`references/models/`** (plugin-shared, addressed via
  `${CLAUDE_PLUGIN_ROOT}`) — `index.md` (model → family → file routing),
  one file per provider family with 2026-sourced guidance, `generic.md`
  for the model-agnostic core. Volatile facts carry source + date lines so
  staleness is visible.
- **Separation rubric (not a hard-coded list):** a constraint goes into the
  executor spec iff removing it could change *what work is done or what
  answer is correct*; it stays at the parent iff it only changes *how the
  finished result reads*. Quantities, scope filters, time ranges, source
  requirements, environment facts survive delegation; tone, length,
  formatting, persona stay behind. Ambiguous cases ("exactly three
  alternatives") default to the spec side.
- **Evals** — `evals/activation/cases.jsonl` (should/shouldn't/ambiguous,
  derived from the corpus), `evals/quality/pairs/`, and
  `scripts/eval_activation.py` driving fresh-context `claude -p` runs. The
  existing telemetry recorder already logs `PreToolUse` with a `Skill`
  matcher, giving a machine-readable activation signal per session.

**Why this over alternatives:** a single mega-skill can't separate the
always-loaded automatic surface from the argument-driven manual surface and
would blow the description budget; a dozen micro-skills multiplies
discovery surfaces that all compete in the same 1,536-char listing economy.
Two skills with shared references is the smallest shape that covers both
entry points. Hooks (`UserPromptSubmit`) were considered for deterministic
routing and rejected as the primary mechanism — the task requires the
supported skill-discovery path; a hook remains a documented fallback lever
if measured recall proves insufficient.

---

## Implementation units

### U1. Corpus mining and prompt-pattern analysis

**Goal:** the empirical foundation — semantic prompt families and eval seed
cases from Boden's real prompts.

**Files:** `scripts/corpus_mine.py` (new), `docs/research/prompt-pattern-analysis.md`
(new), `evals/activation/cases.jsonl` (new, seeded here, finalized in U7).

**Approach:** extract `author.role == "self"` messages (plus
first-message/follow-up position and preceding-turn snippets) from the
assistant platforms; bucket by observable features (length, fragment-ness,
typos/slang/profanity markers, deixis like "this/that/it", correction
markers, mixed format+task instructions); then cluster semantically into
families (debugging frustration, continuation fragments, vague lookup,
recommendation-with-dissatisfaction, meta-discussion, acknowledgments,
already-well-formed prompts, …). Sanitize examples (strip names/secrets).
Derive positive/negative/ambiguous activation cases with the conversation
context each requires.

**Test scenarios:** miner runs against the real corpus without schema
errors and reports per-platform counts; spot-check 20 sampled extractions
are genuinely self-authored; each named family carries ≥5 sanitized
examples; negative families (meta-discussion, acknowledgment, detailed
prompts) are represented.

### U2. 2026+ research sweep and model-guidance references

**Goal:** the source inventory and the distilled reference tree the skills
load.

**Files:** `docs/research/prompt-engineering-sources-2026.md` (new),
`references/models/index.md`, `references/models/anthropic.md`,
`references/models/openai.md`, `references/models/google.md`,
`references/models/generic.md`, plus other provider files where current
evidence exists (all new).

**Approach:** read the required Anthropic set in full (prompting best
practices, overview, develop-tests, increase-consistency, Sonnet 5 /
Opus 5 / Fable 5 pages, Agent Skills overview + best practices,
code.claude.com/docs/en/skills, cookbook, anthropics/skills), then the
cross-provider set (OpenAI, Google, Mistral, DeepSeek, xAI, Meta, Cohere,
Qwen, credible model-agnostic work). Delegate independent provider tracks
to parallel research subagents. For every source record: URL, publisher,
2026-dated / undated-but-current status. Distill differences (e.g. Fable 5
vs Opus 5 verification guidance) as per-family notes rather than one
universal rule. Carry the corrected claim wordings from the superseded
plan's audit (MAST ratios, C4BP 30% scoping, persona-null scope) into
anything that cites them. Note: earlier browsing found Chrome DNS failures
for several non-Anthropic hosts on this machine — use the working fetch
path and record any source that stays unreachable.

**Test scenarios:** every inventory row carries a recency status; no
reference file states model-specific advice without a 2026-current source;
`index.md` routes every example target (current Anthropic/OpenAI/Gemini
names, `generic`, an unknown string) to an existing file or the documented
fallback.

### U3. `prompt-runtime` skill (automatic router/compiler)

**Goal:** the core inline skill implementing recognize → compile → delegate
→ render.

**Files:** `skills/prompt-runtime/SKILL.md`,
`skills/prompt-runtime/references/compile-spec.md`,
`skills/prompt-runtime/references/context-recovery.md` (all new).

**Dependencies:** U1 (families drive `description`/`when_to_use` wording),
U2 (compile guidance cites the distilled core).

**Approach:** description/`when_to_use` written from corpus families in
natural user phrasing, within the 1,536-char combined cap — semantic
coverage over phrase-stuffing. Body: activation self-check (do NOT engage
for meta-discussion, acknowledgments, already-strong prompts — minimal
intervention rule), compile procedure (real objective, recovered context,
constraints, acceptance criteria, safe assumptions logged), separation
rubric, delegation contract (specialist framing, no chain-of-thought
requests, no ritual scaffolding), question gate (pause only for
user-only facts, irreversible actions, real scope changes), render-back
rule. Follows `docs/prompt-style.md`.

**Test scenarios:** frontmatter parses and respects field constraints;
SKILL.md within line ceiling; references resolve and are linked exactly
once; dry-run transcript checks on five corpus examples (the "winmerge
after Fedora-KDE statement" case must carry the constraint into the spec;
"less writing more code snippets" must split into executor evidence
requirement + parent brevity).

### U4. `prompt-optimizer` skill (manual, target-model argument)

**Goal:** user-invocable optimizer/debugger:
`/prompt-optimizer [target-model] <prompt>`.

**Files:** `skills/prompt-optimizer/SKILL.md` (new).

**Dependencies:** U2 (model index + guidance files), U3 (shared compile
procedure — reference, don't duplicate).

**Approach:** `disable-model-invocation: true`; parse `$ARGUMENTS` — first
token checked against `references/models/index.md`; unknown model →
family/generic fallback stated in output; omitted → model-agnostic or
inferred when unambiguous. Output: the engineered prompt + a short note of
what changed and why + offer to execute. Explicitly not the same concept
as `model:` frontmatter (which is set only if evidence favors a specific
executing model).

**Test scenarios:** `/prompt-optimizer sonnet-5 <prompt>` applies
Sonnet-5-family guidance; unknown target `foo-9` falls back gracefully and
says so; no target → generic path; a prompt that is already excellent
returns near-unchanged with that judgment stated.

### U5. Delegation and presentation wiring

**Goal:** the executor pool and render-back behavior work end to end.

**Files:** `skills/prompt-runtime/references/compile-spec.md` (extend),
`agents/*.md` (only if an executor gap is proven — default: no changes).

**Dependencies:** U3.

**Approach:** map compiled-spec task types to the existing agent roster
(research → research-analyst, diagnosis → regression-investigator,
implementation → implementation-engineer, …; general-purpose as fallback).
The spec travels as the Task prompt — self-contained, since subagents don't
see the conversation. Presentation block never enters the Task prompt; the
parent applies it to the returned result. Verifier subagents
(adversarial-critic) reserved for consequential outputs — a dispatch
decision, not always-on (Fable 5 vs Opus 5 guidance conflict is recorded,
neither hard-coded).

**Test scenarios:** live end-to-end run of ≥3 corpus-derived tasks in a
scratch project: executor prompt contains all semantic constraints and no
presentation directives (inspect actual Task inputs via transcript/
telemetry); final answer honors presentation preference; a fragment
follow-up resolves against planted earlier context.

### U6. Mission-skill migration and repo metadata

**Goal:** legacy isolated, plugin metadata/tests/docs reflect the new
architecture.

**Files:** `docs/research/mission-migration-assessment.md` (new),
`skills/mission*/SKILL.md` (description edits: legacy marker + stop
competing with prompt-runtime for discovery), `.claude-plugin/plugin.json`,
`.claude-plugin/marketplace.json`, `CLAUDE.md`, `AGENTS.md`,
`tests/test_runtime_conformance.py`, `docs/prompt-style.md` (model-name
rule re-scope).

**Dependencies:** U3, U4 (new skills exist before tests are retargeted).

**Approach:** assess what actually depends on mission commands (existing
`.mission/` ledgers, telemetry `mission_active` flag, installed hosts);
demote mission skills — `disable-model-invocation: true` on the mission
orchestrator so it no longer auto-triggers on broad asks (prompt-runtime
owns that surface), keep manual invocation for compatibility; document
why. Version bump across plugin.json + all skill `metadata.version`.
Conformance tests: add new skills to the roster checks, re-scope the
model-name hazard grep to exempt `references/models/` data files, keep it
for all runtime instruction surfaces.

**Test scenarios:** `python3 -m unittest discover -s tests` passes;
hazard grep still fails if a model name appears in
`skills/*/SKILL.md` bodies or `agents/*.md`; telemetry doctor stays clean;
`mission_active` behavior documented as unaffected.

### U7. Activation evals

**Goal:** measured recall/precision for automatic activation; tuned
discovery metadata.

**Files:** `evals/activation/cases.jsonl` (finalized),
`scripts/eval_activation.py` (new), `docs/research/activation-eval-results.md`
(new).

**Dependencies:** U1, U3, U6 (mission skills must already be demoted or
they contaminate routing).

**Approach:** each case = prompt (+ optional planted prior turns) +
expected activation verdict + family tag. Runner launches fresh-context
`claude -p` sessions in a scratch workspace with the plugin installed,
detects prompt-runtime invocation from the JSON transcript or the
telemetry store, and reports recall, precision, FP/FN by family. Include
all twelve required case classes (should/shouldn't/ambiguous, fragments,
slang, typos, frustration, disorganized-detailed, already-excellent,
conversational, adversarial keyword-overlap, context-dependent). Iterate
`description`/`when_to_use` on failures; rerun after every metadata change.
Fresh contexts keep authoring-conversation leakage out.

**Test scenarios:** runner handles a mid-suite session failure without
corrupting results; results reproducible across two runs within expected
stochastic variance; final metrics table reports per-family numbers; at
least one adversarial case initially failing is documented with the tuning
that fixed it.

### U8. Quality evals, verification, final summary

**Goal:** evidence the runtime improves outcomes, plus the architecture doc
and final report.

**Files:** `evals/quality/pairs/` (new), `docs/research/quality-eval-results.md`
(new), `docs/architecture.md` (new), final summary (chat +
`docs/research/`).

**Dependencies:** U5, U7.

**Approach:** 8–12 representative corpus prompts (including hard ones) run
A (baseline, plugin's runtime disabled via `skillOverrides`) vs B (runtime
path), fresh contexts both sides. Grade intent preservation, context
recovery, constraint survival, invented-requirement count, thoroughness,
presentation compliance, token overhead, verbosity of the rewritten
prompt. Use a fresh-context verifier subagent to grade rather than the
authoring context. Architecture doc covers the nine required explanation
points; final summary leads with what/where/changes/results/limitations.

**Test scenarios:** every reported pass/fail traces to an actual
transcript artifact on disk; at least one failure case analyzed and
iterated before the final rerun; token overhead reported per pair, not
hand-waved.

---

## Key technical decisions

- **Inline skill + Task delegation, not `context: fork`** — fork loses the
  conversation, and context recovery is the product. (Verified constraint.)
- **Two skills, shared plugin references** — smallest architecture covering
  automatic + manual entry; discovery surfaces stay within the 1,536-char
  listing economy.
- **Rubric-based constraint separation** — functional test (changes the
  work vs changes the rendering), not a phrase list; ambiguity defaults to
  the executor spec.
- **Existing agents kept as executor pool** — chassis are sound;
  mission ceremony above them is what gets removed from the automatic path.
- **Telemetry reused as eval instrumentation** — the recorder already
  captures Skill invocations per session; activation detection needs no new
  infrastructure.
- **Model-name conformance rule re-scoped, not dropped** — instruction
  surfaces stay model-agnostic; model-guidance data files are the one
  sanctioned home for model names.

## Risks

- **Activation recall may be structurally capped** — discovery depends on
  the host model choosing the skill; if tuned metadata still under-fires on
  fragments, the documented fallback is a `UserPromptSubmit` hook injecting
  a one-line router hint (kept out of scope unless evals force it).
- **Eval cost/flakiness** — headless runs cost API budget and are
  stochastic; bounded case counts and per-family reporting keep it honest.
- **Corpus privacy** — examples entering the repo are sanitized; raw
  extractions stay outside the repo.
- **Description competition** — other installed plugins' skills share the
  listing; eval in a scratch workspace mirroring the real host set where
  feasible.

## Execution order

U1 and U2 in parallel (both research; U2 delegates provider tracks to
subagents). Then U3 → U4 + U5. Then U6. Then U7 (iterate with metadata
tuning). Then U8.
