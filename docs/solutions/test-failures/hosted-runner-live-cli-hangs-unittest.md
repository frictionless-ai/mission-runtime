---
title: Hosted runner test hung unittest discover by spawning live Claude CLI
module: evals
date: 2026-09-01
problem_type: test_failure
category: test-failures
component: testing_framework
severity: high
symptoms:
  - "unittest discover -s evals hung for minutes"
  - "claude child processes visible when the binary was on PATH"
  - "HostedRunnerTests spawned run_hosted_runner.py --host claude with no --live guard"
  - "Live A/B ran over all session-pattern plus archive cases"
root_cause: test_isolation
resolution_type: code_fix
related_components:
  - "tooling"
  - "development_workflow"
tags:
  - "hosted-runner"
  - "unittest-discover"
  - "live-cli"
  - "test-isolation"
  - "timeout"
  - "smoke-test"
---

# Hosted runner test hung unittest discover by spawning live Claude CLI

## Problem

`evals/test_session_patterns.py` (`HostedRunnerTests`) spawned `scripts/run_hosted_runner.py --host claude` with no `--live` guard. Per this session's reconstruction (no parent commit to quote), that default invoked the host CLI when `claude` was on PATH, and the test subprocess had no timeout. `PYTHONPATH=. python3 -m unittest discover -s evals` hung for minutes with `claude` children visible. The current-tree contract below is grounded in the working copy, not a merged SHA. The fix is pending/uncommitted as of 2026-09-01.

## Symptoms

- `PYTHONPATH=. python3 -m unittest discover -s evals` sat for minutes instead of finishing the offline suite.
- Process listing showed `claude` children whose parent was the hosted-runner invocation from `HostedRunnerTests`, not a developer-started live eval.
- The hung subprocess never returned. Per this session's reconstruction, a live host CLI was running and `subprocess.run` had no timeout. The current `--live` path is what loads session-pattern plus archive cases (`scripts/run_hosted_runner.py:54-57`); do not treat that count as a witnessed pre-fix default.
- `HOSTS` maps both `claude` and `copilot` (`scripts/run_hosted_runner.py:61-72`). The current default does not invoke either; PATH-auto-live is the pre-fix reading, not the working-copy contract.

## What Didn't Work

- The first investigation treated the hang as a slow unittest. That framing was wrong: wall-clock was dominated by live host CLI children, not Python test work.
- The process list then showed `claude` children spawned by `HostedRunnerTests`. Killing those children without changing the default path still left the next `unittest discover` able to respawn them. The hang was in the default invocation contract, not a stuck process.
- Adding a timeout on the test alone, without making the script refuse to invoke the host CLI unless `--live` is passed, would still start live A/B work and then fail or leave orphans when the timeout fired. The script default had to stop spawning.
- (session history) An earlier session treated the hosted runner as theater — `which()` plus the same local inspector, so CI jobs claimed a host result without invoking a CLI. Adding a real live path without a default-off gate is what made discover hang.

## Solution

The working-copy default is inspector smoke on one fixture. Live host CLI is opt-in.

`scripts/run_hosted_runner.py` documents that contract at the top of the file: inspector smoke by default, live CLI only with `--live`, and unittest/CI smoke must not pass `--live` because that path invokes the host CLI and will hang a discover run if `claude` is on PATH (`scripts/run_hosted_runner.py:1-5`).

The smoke fixture is a single id. `SMOKE_CASE_ID` is `"sp-frustration-env"` (`scripts/run_hosted_runner.py:52`). Smoke reads only `evals/session-patterns/cases.json`. `--live` expands the case list to that file plus `evals/session-patterns/archive-cases.json` (`scripts/run_hosted_runner.py:53-57`).

`--live` is an explicit `store_true` flag whose help text restates that unittest and CI smoke must not pass it (`scripts/run_hosted_runner.py:229-233`). Case-file selection then branches: an explicit `--cases` list wins; otherwise `--live` uses `LIVE_CASES` and the default uses `SMOKE_CASES` (`scripts/run_hosted_runner.py:238-243`). After load, a missing `--live` further filters to `SMOKE_CASE_ID` only (`scripts/run_hosted_runner.py:251-252`). That is the second guard: even if someone pointed `--cases` at the archive, the default path still collapses to the smoke id unless `--live` is set (an explicit `--case-id` still wins, `scripts/run_hosted_runner.py:249-250`).

The spawn gate is a single condition. After resolving the host binary with `_which`, each case skips CLI invocation when `args.dry_run or not exe or not args.live` (`scripts/run_hosted_runner.py:278`). Without `--live` the recorded reason is `"smoke"` (`scripts/run_hosted_runner.py:279-280`). Only the fall-through after that gate calls `_invoke` on the host `run` argv (`scripts/run_hosted_runner.py:289-290`). `claude` / `copilot` on PATH is therefore not enough; `--live` is required.

Before (per this session's conclusion — the pre-fix default is not in git history because there are no commits yet): `HostedRunnerTests` spawned `scripts/run_hosted_runner.py --host claude` with no `--live` concept, so a found `claude` binary ran live A/B across session-pattern plus archive cases, and `subprocess.run` had no timeout.

After (current tree):

```python
# scripts/run_hosted_runner.py:278-287 — default never reaches _invoke
if args.dry_run or not exe or not args.live:
    if not args.live:
        reason = "smoke"
    ...
    entry["cli"] = {"ran": False, "reason": reason}
    results.append(entry)
    continue
```

Smoke JSON is a short payload, not the live summary. When `not args.live`, the script writes `host`, `generated_at`, `cli_found`, `skipped: True`, `case_id` from the first (and only) result, `inspector`, and `raw_text_written: False` (`scripts/run_hosted_runner.py:321-331`). Live output is a different shape (`blinded`, `summary`, `cases`, `scripts/run_hosted_runner.py:333-353`).

`HostedRunnerTests.test_hosted_runner_writes_case_id_only` now asserts that contract. It still invokes the script with `--host claude` and `--out` only — no `--live` (`evals/test_session_patterns.py:135-143`). The subprocess has `timeout=20` (`evals/test_session_patterns.py:147`). After a zero exit it asserts `case_id == "sp-frustration-env"`, `skipped` is true with the message `"discover must not invoke the host CLI"`, `raw_text_written` is false, the payload does not contain fixture raw text (`"bro why"`), and inspector delta is positive (`evals/test_session_patterns.py:150-156`).

CI smoke jobs must not pass `--live`. `.github/workflows/eval-runners.yml` runs the claude job as `PYTHONPATH=. python3 scripts/run_hosted_runner.py --host claude --out evals/local-runs/claude-review.json` (`eval-runners.yml:35`) with an adjacent comment: do not pass `--live`; that invokes the CLI and hangs CI (`eval-runners.yml:36`). The copilot job is the same shape without `--live` (`eval-runners.yml:51`). `local-harness` still runs `evals.test_session_patterns`, which includes `HostedRunnerTests` (`eval-runners.yml:17-18`).

`evals/README.md` documents the hosted-runner default as inspector smoke on one case that does not spawn `claude` or `copilot`, and shows live A/B as opt-in via `--live` (`evals/README.md:61-68`). The offline suite command remains `PYTHONPATH=. python3 -m unittest discover -s evals -v` (`evals/README.md:86-87`).

Per this session's verification (not a tree claim): the hosted test finished in about 0.37s, and the full suite was 99 tests in about 15s.

## Why This Works

The hang was not a slow inspector or a unittest discovery cost. The default path treated “host binary exists” as permission to run a live A/B. `HOSTS` maps `claude` and `copilot` to real binaries (`scripts/run_hosted_runner.py:61-72`). `_which` returns the first name found on PATH (`scripts/run_hosted_runner.py:109-114`). `_invoke` then runs that argv with a 120s default timeout per call (`scripts/run_hosted_runner.py:227`, `scripts/run_hosted_runner.py:117-125`). Two run arms plus a grader per case, times the full session-pattern plus archive set, is minutes of CLI work. The test subprocess had no timeout, so discover waited for all of it.

The root cause is a missing opt-in on a side-effecting default: unittest and CI used the same entry point as a paid live eval. Filtering to `SMOKE_CASE_ID` and emitting inspector JSON is not enough if the script still calls `_invoke` when the binary is found. The `not args.live` clause in the skip gate (`scripts/run_hosted_runner.py:278`) is the behavior change that stops the spawn. `skipped: True` in the smoke payload (`scripts/run_hosted_runner.py:327`) is the signal the test can assert without inspecting process lists.

`--live` remains the explicit live path. It loads `LIVE_CASES` (`scripts/run_hosted_runner.py:240-241`), skips the smoke-id filter (`scripts/run_hosted_runner.py:251-252`), and reaches `_invoke` when a binary is present (`scripts/run_hosted_runner.py:289-290`). That is intentional and documented; unittest and CI must not take it.

Killing `claude` children failed as a fix because the next discover reconstructed the same argv. Changing only the test timeout would turn a hang into a timeout failure while still launching host CLIs. Changing the script default plus asserting `skipped: true` with `timeout=20` closes both the spawn and the undetected-regression holes.

## Prevention

- Keep the default of `scripts/run_hosted_runner.py` as inspector smoke. Never add a PATH-present auto-live fallback. The skip condition must keep `not args.live` (`scripts/run_hosted_runner.py:278`).
- Do not pass `--live` from unittest or from CI smoke jobs. `HostedRunnerTests` argv is `--host claude --out <dest>` only (`evals/test_session_patterns.py:136-143`). The claude workflow step must stay without `--live` (`eval-runners.yml:35-36`); same for copilot (`eval-runners.yml:51`).
- Keep `HostedRunnerTests` assertions that lock the smoke JSON: `skipped` is true, `case_id` is `sp-frustration-env`, `raw_text_written` is false, and `timeout=20` (`evals/test_session_patterns.py:147-154`). If a future change reintroduces live spawn, this test fails in ≤20s instead of hanging discover.
- Treat `unittest discover -s evals` as an offline suite. Live host A/B is a separate, documented command: `scripts/run_hosted_runner.py --host claude --live --limit 1` (`evals/README.md:68`). A PR that adds `--live` to a smoke job or drops the `skipped` assertion is a regression of this hang.
- When a “slow unittest” is reported for this suite, check for host CLI children before profiling Python. The previous miss was assuming slowness instead of an accidental live spawn.
- Merge state is pending/uncommitted as of 2026-09-01. Do not cite a SHA for the fix.

## Related Issues

- Operational docs: `evals/README.md` (hosted runner + offline suite). No prior `docs/solutions/` learning; GitHub issue search skipped (no remotes).
