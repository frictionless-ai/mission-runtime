# Scorecard

One JSON object per case. Write with:

```bash
python3 skills/live-eval/scripts/record.py < scorecard.json
```

Required keys:

```
id                  case id
source              must be "live-skill"
executor            self | fork
consulted_skill     true | false
route               uplift | pass
gaps                list of G1–G8, or []
klass               protected | complete | register-only | delegation-self | null
contract            ExecutionContract object (empty fields omitted)
compiled_prompt     string, empty when route is pass
target_model        snapshot or null
isolation           { engineer_saw_conversation: false, engineer_saw_raw_message: false }
pass                true | false
fail_reasons        list of strings
```

Optional workspace keys (also accepted as `record.py` flags):

```
skill_name          skill directory (e.g. intent-runtime)
eval_id             integer id from that skill's evals/evals.json
arm                 with_skill | without_skill | old_skill
assertion_results   [{text, passed, evidence}, ...]
timing              {total_tokens, duration_ms}
ab                  {arm_a, arm_b, winner}
```

When `skill_name`, `eval_id`, and `arm` are set, `record.py` also writes
`evals/workspaces/<skill>/iteration-N/eval-<slug>/<arm>/grading.json`.
Evidence must quote or point at the output. Do not write raw user text
into workspace logs — the prompt stays in `evals/evals.json`.
