---
title: Compile-Spec Dialect - Plan
type: feat
date: 2026-09-01
topic: compile-spec-dialect
artifact_contract: ce-unified-plan/v1
artifact_readiness: implementation-ready
product_contract_source: ce-brainstorm
execution: code
---

# Compile-Spec Dialect - Plan

## Goal Capsule

- **Objective:** A casual user message compiles to one standalone spec the executor can run: the existing compile-spec skeleton. The offline inspector fails a wrong-shape spec. The live skill and prompt-engineer emit that same skeleton, and a hosted or manual check can show a mismatch.
- **Product authority:** The compile-spec Template and Dialect are the shape. Surrounding work (self-handhold, reopening vendor dialects, teaching users to write prompts) is not active scope.
- **Execution profile:** Offline suite first. Hosted live A/B only behind an explicit opt-in flag. Never write ExecutionContracts to disk or telemetry.
- **Stop conditions:** Shape-check and renderer tests fail closed. A host binary on PATH is not permission to run. A safety refusal stays a refusal.
- **Tail ownership:** Implementer removes abandoned heading aliases and dead portable-base xor wording. Do not leave a second template in the renderer.
- **Open blockers:** None.
- **Product Contract preservation:** changed: Outstanding Questions — resolved by KTD1 and KTD2; no R/A/F/AE ID change.

---

## Product Contract

### Summary

Ship one compiled-spec skeleton. Offline compile, the live skill, and prompt-engineer all emit it. The inspector can fail a spec that is not in that shape, without making live host A/B the default suite.

### Problem Frame

Prompt-ese research named Markdown, XML, Pythonic routing, and ReAct as the dialects that turn a brainless ask into executor-quality work. This runtime already chose a hybrid on the compile-spec page and promised not to teach users to write prompts. What ships is a third heading set. Portable-base guidance forbids mixing Markdown and XML. The inspector scores constraint survival, so a chatty compiled prompt can still look like a lift. The user still has to hope the live path matches the page.

### Key Decisions

- **One skeleton, not a headings-only lint.** Lint alone would leave the portable-base / compile-spec split in place. (session-settled: user-directed — chosen over lint-as-gate and raw contract fields: three emitters must speak one shape) Governs R1, R5, R6, R7.
- **Ship the existing hybrid dialect.** Do not reopen 2026 vendor dialects in this plan. (session-settled: user-directed — chosen over reopening XML/Python/ReAct and over docs-only: the miss is what ships, not missing research) Governs R2, R3, R4, R11.
- **Done includes live emit, not only the offline inspector.** (session-settled: user-directed — chosen over inspector-only and over "I have to notice it in chat": a hosted or manual check can show a mismatch) Governs R8, R9, R10.
- **Do not teach users to write prompt-ese.** (session-settled: user-directed — chosen over a prompt-coach skill: STRATEGY and the original product) Governs R13.
- **Named Gemini targets may use one delimiter via adapters.** Portable-base stays the hybrid. Governs R12.

### Actors

- A1. Casual user — writes like a human; never required to speak prompt-ese.
- A2. Live skill — recovers the job and compiles the skeleton.
- A3. Prompt-engineer — renders the contract into the same skeleton; never sees the conversation.
- A4. Forked executor — sees only the compiled spec.
- A5. Offline inspector — fails a wrong-shape spec without invoking a host CLI.

### Key Flows

- F1. Casual ask becomes a standalone spec
  - **Trigger:** A1 sends a job that classify does not skip.
  - **Actors:** A1, A2, A3, A4
  - **Steps:** Infer and compile the contract. Render the compile-spec skeleton (inline when trivial; otherwise A3). Dispatch A4 with that spec only.
  - **Outcome:** A4 has every required heading and the recovered facts; nothing points at "the conversation above."
  - **Covered by:** R1, R2, R5, R6, R7

- F2. Wrong shape fails offline
  - **Trigger:** A compiled spec is graded in the offline suite.
  - **Actors:** A5
  - **Steps:** Check required headings, XML isolation of recovered/untrusted text, no presentation in Constraints, no ReAct or chain-of-thought ritual, no conversation pointer.
  - **Outcome:** A miss fails the suite. A host binary on PATH is not permission to run.
  - **Covered by:** R8, R10

- F3. Live mismatch is visible
  - **Trigger:** Someone checks that A2/A3 match the skeleton.
  - **Actors:** A2, A3, A5
  - **Steps:** Run a hosted or manual check that compares live emit to the skeleton.
  - **Outcome:** The mismatch is visible. The default offline suite still does not spawn a host CLI.
  - **Covered by:** R9, R10

```mermaid
flowchart TB
  user[Casual user message] --> skill[Live skill compile]
  skill --> skeleton[Compile-spec skeleton]
  engineer[Prompt-engineer] --> skeleton
  offline[Offline compile] --> skeleton
  skeleton --> exec[Forked executor]
  inspector[Offline inspector] --> skeleton
```

### Requirements

**Skeleton**

- R1. Every compiled spec uses the compile-spec template headings, each present and non-empty. A heading may be the template's explicit `n/a` where the compile-spec already allows that.
- R2. Markdown headers are the chassis. XML wraps only recovered or untrusted user data and negation lines. The whole spec is not XML-wrapped.
- R3. Pythonic `if` / `elif` appears only when the job has mutually exclusive paths. A linear job is not turned into a class or function definition.
- R4. The compiled spec does not contain ReAct-as-text, "think step by step," or other reasoning-echo ritual.

**Emitters**

- R5. Offline compile emits the R1 skeleton.
- R6. The live skill emits the R1 skeleton.
- R7. Prompt-engineer emits the R1 skeleton from the contract only. It does not see the conversation and does not add motives.

**Checks**

- R8. The offline inspector fails a spec that misses a required heading, leaks recovered text outside XML, puts presentation in Constraints, includes R4 ritual, or points at the conversation.
- R9. A hosted or manual check can show that live skill or prompt-engineer emit differs from the R1 skeleton.
- R10. The default offline suite never invokes a live host CLI. A host binary on PATH is not permission to run.

**Portable-base vs named targets**

- R11. Portable-base guidance matches R2. It does not require choosing Markdown or XML exclusively.
- R12. A named Gemini target may use one delimiter via adapters. That exception does not change portable-base.
- R13. No user-facing surface teaches prompt-ese or asks the user to rewrite the ask as a structured prompt.

### Acceptance Examples

- AE1. Casual ask, recovered environment
  - **Covers R1, R2, R5, R6.**
  - **Given:** A prior turn stated an environment fact. The user sends a fragment that depends on it.
  - **When:** The runtime compiles.
  - **Then:** The spec has every template heading. The environment fact is inside XML, not mixed into the objective as prose the executor could treat as an instruction.

- AE2. Linear job, no Python costume
  - **Covers R3.**
  - **Given:** The job is a single linear change.
  - **When:** The spec is rendered.
  - **Then:** There is no class or function wrapper. Branching `if` / `elif` is absent.

- AE3. Inspector catches a third template
  - **Covers R8.**
  - **Given:** A compiled prompt uses `Task` / `Done when` instead of the compile-spec headings, or leaves recovered text outside XML.
  - **When:** The offline inspector grades it.
  - **Then:** The case fails. No host CLI was started.

- AE4. Live mismatch without hanging the suite
  - **Covers R9, R10.**
  - **Given:** Live emit disagrees with the skeleton.
  - **When:** The hosted or manual check runs.
  - **Then:** The mismatch is visible. The default offline suite still exits without a live host spawn.

- AE5. Already-structured prompt
  - **Covers R13.**
  - **Given:** The user already named the outcome, the constraints, and a check.
  - **When:** Classify runs.
  - **Then:** The turn passes through. The runtime does not rewrite it into prompt-ese or coach the user.

### Success Criteria

- A planner can implement without inventing a second heading set or a user-facing prompt coach.
- Offline green never means "a host CLI ran."
- A reviewer can fail a spec on shape without reading the original user message.

### Scope Boundaries

**In**

- One shipped skeleton across offline compile, live skill, and prompt-engineer.
- Inspector dialect/shape checks.
- Reconciling portable-base guidance with the hybrid dialect.
- A hosted or manual live-mismatch check that stays off the default suite.

**Deferred for later**

- Reopening the dialect against vendor pages (more XML on Claude, drop Python, Gemini as portable-base xor).
- Restoring a missing research citation file as its own deliverable.

**Outside this product's identity**

- Teaching users to write prompt-ese.
- ReAct-as-text in the compiled spec.
- Sending the executor raw contract fields instead of a compiled spec.
- Telemetry or disk writes of ExecutionContracts.

### Deferred to Follow-Up Work

- Restore `docs/research/prompt-engineering-sources-2026.md` as a citation file. Not required for the skeleton to ship.

<!-- ce-section: work-relationships -->
### How This Work Fits Together

This plan owns the shipped compiled-spec shape. The broader prompt-ese and session-quality work is the current understanding, not a roadmap.

- Self-handhold loop ownership — Can proceed independently of this plan; do not regress it.
- Named-target adapter exceptions — Depends on portable-base staying the hybrid in this plan.
- Vendor-dialect reopen / research citation restore — Can proceed independently of this plan.

### Dependencies / Assumptions

- The compile-spec Template and Dialect already name the intended product shape. This plan ships that shape; it does not invent a new one.
- Hybrid Markdown-plus-XML is acceptable for unknown targets. Gemini's one-delimiter rule is a named-target concern (R12).
- Field mapping and the live-mismatch check are decided in KTD1 and KTD2.

### Outstanding Questions

None remaining. Field mapping is KTD1. Live-mismatch check is KTD2.

### Sources / Research

- Compile-spec Template, Dialect, and Pre-dispatch check in `skills/intent-runtime/references/compile-spec.md`.
- Portable-base "one delimiter" rule in `references/models/generic.md` (cites `docs/research/prompt-engineering-sources-2026.md`, which is not in the tree).
- Product stance in `STRATEGY.md`: infer like a collaborator; do not teach users to write better prompts.
- Hosted-runner hang learning in `docs/solutions/test-failures/hosted-runner-live-cli-hangs-unittest.md`: default is inspector smoke; `--live` is a separate command.
- 2026 vendor read: XML still recommended when a prompt mixes instructions with untrusted context (Claude); Markdown-plus-XML is documented on GPT; Gemini docs prefer one delimiter; ReAct-as-text is absorbed by native tool-use and should not be compiled into the executor prompt; Pythonic-vs-YAML is not a first-party dialect.

---

## Planning Contract

### Key Technical Decisions

- KTD1. **Map ExecutionContract fields onto compile-spec headings; do not add a heading.** Objective ← objective plus requested action and deliverable. Why ← stated motive or the template `n/a`. Recovered context ← relevant context, artifacts, and previous failures, inside `<recovered>`. Constraints ← hard constraints and authority; each negation is a `<negation>` line. Scope ← recommended cohesive scope. Non-goals ← what a reasonable executor might add that expansion `none` refuses. Evidence ← success conditions. Output ← response contract. Assumptions ← assumptions and reversible choose-and-note. Chassis ← roster name from the compile-spec map. (session-settled: user-approved — chosen over inventing extra headings: compile-spec is the product shape) Instantiates R1, R2.

- KTD2. **Live-mismatch check is an opt-in hosted fixture, not a default CI job.** Someone can run it by hand. Unittest and default workflow jobs stay inspector smoke. (session-settled: user-directed — chosen over documented-manual-only and over a new default CI live job: R9 without repeating the hang) Instantiates R9, R10.

- KTD3. **One shared shape-check, used by the renderer and the inspector.** The renderer emits only what the checker accepts. The inspector fails a string the checker rejects. Do not keep a second heading list in the inspector. (session-settled: user-directed — chosen over inspector-only checks of whatever render emits: one list cannot drift) Instantiates R5, R8.

- KTD4. **Existing content assertions stay on constraint survival.** Tests that look for Fedora, authority, or gold tokens keep doing that. They do not pin `## Task` or `## Done when`. New tests pin the compile-spec headings.

### High-Level Technical Design

Contract fields collapse onto the compile-spec page. Nothing new is invented for the executor.

```mermaid
flowchart TB
  ir[ExecutionContract fields] --> map[KTD1 field map]
  map --> render[Offline render]
  map --> live[Live skill / prompt-engineer]
  render --> spec[Compile-spec skeleton]
  live --> spec
  check[Shared shape-check] --> render
  check --> inspector[Inspector]
  inspector --> spec
  spec --> exec[Forked executor]
  hosted[Opt-in hosted fixture] --> spec
```

### Assumptions

- Existing `test_subagent_dispatch` and session-pattern tests assert tokens inside the compiled prompt, not the old heading names. If a test does pin `## Task`, rewrite it in U2 rather than keep the alias.
- Prompt-engineer remains a render of the contract, not a second compiler. The live skill still builds the contract first.
- Gemini one-delimiter stays in `references/models` adapters only. No new adapter snapshot is required in this plan.

### Sequencing

U1 shared checker, then U2 renderer, then U3 inspector tests, then U4 live instruction surfaces, then U5 opt-in hosted fixture. U5 must not change the unittest default.

### Implementation constraints

- Python 3 standard library only.
- Hook markers stay content-free. Do not log raw prompt text.
- No model names on instruction surfaces except `references/models/`.
- `.mission/` stays out of git via `.git/info/exclude`.

---

## Implementation Units

### U1. Shared shape-check

- **Goal:** One checkable definition of the compile-spec skeleton.
- **Requirements:** R1, R2, R4, R8. KTD3.
- **Dependencies:** None.
- **Files:** `evals/harness/shape_check.py` (create), `evals/test_shape_check.py` (create), `skills/intent-runtime/references/compile-spec.md` (read; cite, do not fork a second heading list).
- **Approach:**
  1. Encode the template heading set from compile-spec as the only source the checker knows.
  2. Reject missing or empty headings, recovered or negation text outside XML, presentation leaked into Constraints, R4 ritual, and conversation pointers.
  3. Accept the template `n/a` for Why.
- **Patterns to follow:** `evals/harness/inspector.py` scoring stays deterministic and stores no raw user text. `evals/harness/compiler.py` is the no-model double, not a live pass.
- **Test scenarios:**
  - Happy path: a spec with every heading and recovered facts in `<recovered>` passes.
  - Covers AE3. A spec that uses `Task` / `Done when` fails.
  - Recovered environment text sitting in Objective fails.
  - "think step by step" or `Thought:` / `Action:` ritual fails.
  - Why equal to the template `n/a` passes.
- **Verification:** Offline tests for the checker pass. The heading list matches compile-spec. No host CLI.

### U2. Renderer emits the skeleton

- **Goal:** Offline compile produces the R1 skeleton via KTD1.
- **Requirements:** R1, R2, R3, R5. KTD1, KTD3. Product Key Decision "One skeleton" Governs R1, R5.
- **Dependencies:** U1
- **Files:** `evals/harness/compiler.py`, `evals/harness/dispatch.py`, `evals/test_subagent_dispatch.py`, `evals/test_session_patterns.py`
- **Approach:**
  1. Rewrite `render()` to emit compile-spec headings using KTD1.
  2. Run the U1 checker on the rendered string before return.
  3. Put exclusive-branch `if` / `elif` only when session or instruction already has mutually exclusive paths.
  4. Keep execution hints in the hints dict. Do not put model names in the prose.
- **Execution note:** Start with a failing checker assertion on current `render()` output, then change `render()`.
- **Patterns to follow:** Current `render()` isolation (contract in, prompt plus hints out). Portable-base when `target_model` is empty.
- **Test scenarios:**
  - Covers AE1. Fragment plus prior environment: every heading present; environment inside `<recovered>`.
  - Covers AE2. Linear change: no class wrapper and no `if` / `elif`.
  - Self-handhold or verify-surface success lines land under Evidence, not a new heading.
  - Empty `target_model` still omits family knobs from the prose.
  - Existing gold-token and authority assertions still find those tokens in the new skeleton.
- **Verification:** `PYTHONPATH=. python3 -m unittest discover -s evals -q` is green. Rendered fixtures pass U1. No `--live`.

### U3. Inspector fails wrong shape

- **Goal:** Inspector uses the shared checker so a third template cannot score as a lift.
- **Requirements:** R8, R10. KTD3, KTD4. Covers F2, AE3.
- **Dependencies:** U1, U2
- **Files:** `evals/harness/inspector.py`, `evals/test_session_patterns.py`, `evals/session-patterns/cases.json` (only if a fixture must demonstrate a shape fail without new user text)
- **Approach:**
  1. Call the U1 checker on the compiled arm. A reject is a fail, not a soft note.
  2. Keep constraint survival and invention scoring.
  3. Do not parse host transcripts. Do not store raw user text beyond existing sanitized fixture fields.
- **Patterns to follow:** Current inspector arm scoring and `raw_text_written: False` on smoke.
- **Test scenarios:**
  - Covers AE3. Hand the inspector a `Task` / `Done when` string; it fails; no host spawn.
  - A well-shaped compiled arm that keeps must-survive tokens still rates as a lift when the naive arm drops them.
  - Invention scoring still fires when a must-not-invent token appears.
- **Verification:** New inspector tests plus the existing session-pattern suite. Default discover does not pass `--live`.

### U4. Live emit surfaces match the skeleton

- **Goal:** Skill, prompt-engineer, and portable-base guidance name the same skeleton.
- **Requirements:** R6, R7, R11, R12, R13. Product Key Decision "hybrid dialect" Governs R2, R11. Covers F1, AE5.
- **Dependencies:** U1
- **Files:** `skills/intent-runtime/SKILL.md`, `skills/intent-runtime/references/compile-spec.md`, `agents/prompt-engineer.md`, `references/models/generic.md`, `docs/prompt-style.md` (only if a sentence still teaches xor delimiters as the compiled-spec rule)
- **Approach:**
  1. Point live compile and prompt-engineer at the compile-spec template and the U1 fail conditions.
  2. Rewrite generic.md "one delimiter" to R2: Markdown chassis, XML wraps only recovered or untrusted user data and negation lines.
  3. Leave Gemini one-delimiter on the named adapter. Do not put a model name in the skill body.
  4. Do not add user-facing prompt-ese coaching. Classify skip for an already-structured prompt stays skip.
- **Patterns to follow:** `docs/prompt-style.md` removal test and no model names on instruction surfaces. Prompt-engineer still receives the contract only.
- **Test scenarios:**
  - Covers AE5. A message that already names outcome, constraints, and a check still classifies as skip.
  - Conformance grep: skill and prompt-engineer do not say "one delimiter" xor. generic.md no longer forbids the hybrid.
  - Prompt-engineer body still forbids seeing the conversation and adding motives.
- **Verification:** `evals/test_skill_spec.py` and existing conformance greps stay green. No new user-facing coach copy.

### U5. Opt-in hosted live-mismatch fixture

- **Goal:** A human can see live emit disagree with the skeleton without hanging unittest or CI smoke.
- **Requirements:** R9, R10. KTD2. Covers F3, AE4.
- **Dependencies:** U1, U3
- **Files:** `scripts/run_hosted_runner.py`, `evals/test_session_patterns.py`, `.github/workflows/eval-runners.yml`, `evals/session-patterns/cases.json` (add or reuse one fixture for shape, not new raw archive text)
- **Approach:**
  1. Keep default hosted runner as inspector smoke on the existing smoke case. `skipped: true` when not `--live`.
  2. Add an opt-in path that, only with `--live`, can grade live compiled text against U1.
  3. Document that CI and unittest must not pass `--live`.
  4. Do not parse host transcript files.
- **Execution note:** This is mostly runner/config. Prefer smoke verification that `--live` is absent from default jobs over expanding live A/B.
- **Patterns to follow:** `docs/solutions/test-failures/hosted-runner-live-cli-hangs-unittest.md`. Smoke payload `skipped: True`, `raw_text_written: False`.
- **Test scenarios:**
  - Covers AE4. Unittest invokes the runner without `--live`; it skips; timeout stays short; no host spawn.
  - CI workflow for the hosted job does not pass `--live`.
  - `--live` without a host binary still does not hang the default suite (the default suite never passes the flag).
- **Verification:** Hosted unittest stays sub-second skip. Workflow file has no `--live` on the smoke job.

---

## Verification Contract

- Offline suite: `PYTHONPATH=. python3 -m unittest discover -s evals -q`
- Do not pass `--live` to `scripts/run_hosted_runner.py` from unittest or default CI.
- Skill spec: `python3 -m unittest evals.test_skill_spec evals.test_skill_evals evals.test_skill_descriptions -q` when those files are touched.
- U2 covers AE1–AE2. U1 and U3 cover AE3. U5 covers AE4. U4 covers AE5.
- A hosted live-mismatch run is optional and manual. Green offline is not a live pass.

---

## Definition of Done

- Every unit's test scenarios exist and pass in the offline suite.
- `render()` output passes the shared shape-check. The inspector fails a third template.
- Skill, prompt-engineer, and generic.md agree on the hybrid skeleton. No user-facing prompt coach.
- Default hosted path remains smoke/skip. CI smoke does not pass `--live`.
- Abandoned `## Task` / `## Done when` aliases are gone from the renderer and from tests that pinned them.
- Product Contract R-IDs still match this file. No ExecutionContract written to disk or telemetry.
