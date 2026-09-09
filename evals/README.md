# Evals

Two official Agent Skills loops, plus the repo's offline harness.

## Description triggers

https://agentskills.io/skill-creation/optimizing-descriptions

Each skill owns:

```
skills/<name>/evals/trigger-queries.json
skills/<name>/evals/train_queries.json
skills/<name>/evals/validation_queries.json
skills/<name>/evals/holdout_queries.json
```

Tune descriptions on train only. Pick an iteration by validation pass
rate. Holdout is fresh queries that never guided wording.

```bash
PYTHONPATH=. python3 scripts/skill_description.py validate
PYTHONPATH=. python3 scripts/skill_description.py split
PYTHONPATH=. python3 scripts/eval_activation.py --skill intent-runtime --split validation --dry-run
```

Drop `--dry-run` when `claude` is on PATH. Default `--cases` still reads
the older `evals/activation/cases.jsonl` corpus.

## Output quality

https://agentskills.io/skill-creation/evaluating-skills

Cases: `skills/<name>/evals/evals.json`.
Workspace: `evals/workspaces/<name>/iteration-N/`.

```bash
PYTHONPATH=. python3 scripts/skill_eval.py validate
PYTHONPATH=. python3 scripts/skill_eval.py init --skill intent-runtime --iteration 1
PYTHONPATH=. python3 scripts/skill_eval.py preview --skill intent-runtime --iteration 1
```

`preview` is a harness A/B for mapped cases. It is not a live pass.

Follow `skills/live-eval/SKILL.md` for a real agent run. Record:

```bash
python3 skills/live-eval/scripts/record.py \
  --skill intent-runtime --iteration 1 --eval-id 1 --arm with_skill \
  < scorecard.json
```

Repo-level trigger/invariant corpora remain extras for routing and I1–I5.

## Hook only (real process, no model)

```bash
python3 -m unittest evals.test_hook_prescreen -v
```

## Hosted runner

Default is inspector smoke on one case. It does not spawn `claude` or
`copilot`. Live host A/B is opt-in:

```bash
PYTHONPATH=. python3 scripts/run_hosted_runner.py --host claude --out evals/local-runs/claude-review.json
PYTHONPATH=. python3 scripts/run_hosted_runner.py --host claude --live --limit 1
```

Grade a live compiled spec (stdin or a file) without spawning a host:

```bash
PYTHONPATH=. python3 scripts/check_compiled_shape.py compiled-spec.md
```

## Session-pattern A/B (terminal, no model)

```bash
PYTHONPATH=. python3 scripts/run_local_benchmark.py
PYTHONPATH=. python3 -m unittest evals.test_session_patterns -v
```

Archive counts only (no message text):

```bash
PYTHONPATH=. python3 scripts/mine_session_patterns.py --out evals/session-patterns/archive-counts.json
```

## Offline suite

```bash
PYTHONPATH=. python3 -m unittest discover -s evals -v
```

`evals/harness/` is a regex stand-in. Unittest green is not a live pass.

## Other live model scripts

```bash
python3 scripts/eval_quality.py --dry-run
python3 scripts/eval_delegation.py --dry-run
```
