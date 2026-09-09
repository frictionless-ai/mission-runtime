# Final summary — prompt-runtime 0.6.0

## What was implemented

An automatic prompt-engineering skill runtime. A user writes naturally;
the plugin reconstructs a self-contained execution spec, delegates to
an existing specialist chassis, and renders the answer in the user's
style. A manual optimizer accepts an optional downstream target-model
argument. Mission ceremony is isolated as a legacy `/mission` path.

## Where it lives

| Piece | Path |
|---|---|
| Automatic skill | `skills/prompt-runtime/` |
| Manual optimizer | `skills/prompt-optimizer/` |
| Manual authoring | `skills/prompt-engineering/` |
| Model guidance (data) | `references/models/` |
| Upstream snapshots | `docs/research/upstream/` |
| Architecture | `docs/architecture.md` |
| Corpus analysis | `docs/research/prompt-pattern-analysis.md` |
| Source inventory | `docs/research/prompt-engineering-sources-2026.md` |
| Mission migration | `docs/research/mission-migration-assessment.md` |
| Activation cases | `evals/activation/cases.jsonl` (86) + `smoke.jsonl` (12) |
| Quality pairs | `evals/quality/pairs/` (10) |
| Eval runners | `scripts/eval_activation.py`, `scripts/eval_quality.py`, `scripts/eval_delegation.py` |
| Miner | `scripts/corpus_mine.py` |
| Activation results | `docs/research/activation-eval-results.md` |
| Delegation results | `docs/research/delegation-eval-results.md` |
| Quality results | `docs/research/quality-eval-results.md` |

## What changed from the old architecture

- Default UX is no longer “start a mission.”
- `mission` and `mission-brief` are `disable-model-invocation: true`.
- Discovery budget is spent on lazy/fragment/deixis/frustration families
  mined from 10,710 assistant-platform conversations (65,314 self turns).
- Task vs presentation is a functional rubric, not a phrase list.
- Model names are allowed only in `references/models/`.
- Plugin version 0.5.0 → 0.6.0.

## Activation evaluation

86 seeded cases (55 should-trigger, 25 should-not, 6 ambiguous) covering
the twelve required classes. Live evidence is the 12-case smoke set.

Structured detector (Skill tool use only), 7 scored / 5 errors:

- Recall **0.250** (1 true positive, 3 false negatives)
- Precision **1.000** (0 false positives)
- True negatives: 3 (meta, two adversarial)

The one true positive is `find me something better this thing sucks`.
The three false negatives are fragments the host answered directly
(`yeah do that but only fedora`, bitrate-sort debug, `what's this mean`)
even though those phrases are already in `description` / `when_to_use`.
That is the structural recall cap in the plan.

The first smoke run used a string-match detector and reported precision
0.500. Those five “false positives” were mentions of the skill name in
the listing, not invocations. After the detector was restricted to
Skill tool use, the two adversarial cases (`mission` in a comment; a
named one-line typo fix) are true negatives. No description change was
required for that fix.

The documented fallback if recall stays low is a `UserPromptSubmit`
hook — not implemented.

## Downstream quality

10 A/B pair fixtures. Static compile-spec checks (Fedora+KDE recovery,
fragment amendment, style split, deixis packet, bitrate debug) all
passed. Two of three live compile checks passed the U5 bar: semantic
constraints survived into the SPEC, and “less writing” stayed in STYLE.
q-001 timed out. Full live A/B was skipped (weekly rate limit at 99%).

## Remaining limitations

- Automatic activation is still the host model choosing a skill. Measured
  smoke recall is 0.25 on fragments the model can answer itself.
- Full 86-case live activation and 10-pair live A/B were not run.
- Mission skills are demoted, not deleted. Removal is a follow-up.
- The plugin is still named mission-runtime.
- Live compiled specs sometimes omit a roster chassis name; the static
  roster map still names one.
