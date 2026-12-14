# Evals and a trustworthy benchmark

Status: ready
Tracker: issue #1, child TBD

## Change brief

- Every epic task gets one `eval/cases.jsonl` case before its implementation. T0 owns per-case fixtures, scripted turns, the transcript and negative checks; T10 adds the coverage gate.
- `eval/coverage-test.sh` fails when T1–T12 lacks a case, and `verify.sh` runs it.
- No benchmark number is published until `benchmark/CHECKLIST.md` passes.
- The benchmark matrix becomes 3 replicates × 2 models × 2 tasks. Task 2 edits an existing app, so the result covers change work, not only greenfield builds.
- `benchmark/run.py` gains `--task`, `--model`, `--replicates` and `--plan`, and writes median plus min–max summaries.
- `.github/workflows/benchmark.yml` is `workflow_dispatch` only, secret-gated and never a required check.
- README gains a Runs column; the existing numbers read 1 and the section says directional.
- `docs/CONSTRAINTS.md` drops the benchmark-efficiency regression row until a 3-run baseline exists.
- Could break: an old single run is quoted as a result; a missing secret makes a workflow look green; a task-2 fixture drifts from the app the arms built.

## Problem

The published benchmark rests on one run per arm and one greenfield task, so a delta can be model noise, and several epic tasks have no machine-checked eval case. Nothing gates publication.

## Outcome

- `sh verify.sh` is green and `sh eval/coverage-test.sh` covers T1–T12.
- `python benchmark/run.py --plan` reports 12 cells: 2 models × 2 tasks × 3 replicates.
- The manual workflow runs those 12 cells only when the secret exists and says so when it does not.
- Every README benchmark number has a run count, and the old table is labelled 1 run and directional.
- `docs/CONSTRAINTS.md` has no benchmark-efficiency row before the first 3-run baseline.

## Decided

- Case ids are `t<n>-<slug>` (lowercase) and carry a `task` field (`T1`–`T12`). `e1`–`e5` keep their ids. One case per task minimum; extra routing cases are allowed.
- T10 owns the coverage gate, not the case file. A task's build adds its case and records red-before/green-after in the spec log; T10 backfills missing cases.
- The fake agent grows a deterministic handler for every case, so `verify.sh` stays offline while model evals run on demand.
- Benchmark task 2 starts from the task-1 banking app checked in under `benchmark/fixtures/task2/`: add a per-account overdraft limit to the existing withdraw and transfer paths, and pin the current insufficient-funds behavior in a regression test. Both arms get the same fixture.
- The two models are the two families configured in `models.md`; the workflow inputs pin their ids. Three replicates per arm, reported as median and min–max, never as one delta.
- The publish checklist fails closed: no run count, same-model proof, identical task/fixture, acceptance result and seeded evidence means no number.
- The CI job skips with a notice when the secret is absent and is not added to branch-protection required checks.
- Old numbers stay as history, relabelled, rather than deleted.
- Benchmark efficiency returns to `docs/CONSTRAINTS.md` after a 3-run baseline; benchmark acceptance stays there meanwhile.

## Non-goals

- Model evals inside `verify.sh`; verify stays deterministic, offline and fast.
- Automatic publishing, a required benchmark job, or a results dashboard.
- Re-running the old arms to manufacture a 3-run history.
- Changing the skill set or its budgets.

## Constraints

- No network in `verify.sh`; model runs happen only in the manual job or locally.
- Both arms use the same task text, fixture, model and harness.
- No secrets, tokens, emails or env values in committed artifacts or the README.
- `tests/skills-test.sh` budgets and the skill count stay unchanged.
- A case changes only together with its task; do not weaken a check to make a model run pass.

## Tasks

- [ ] Add the missing per-task cases (e1–e5 stay; T0 owns turns, stubs, transcript and negative checks), write `eval/coverage-test.sh`, and wire it into `verify.sh`.
- [ ] Write `benchmark/CHECKLIST.md` with one checkable row per publication rule (runs, model match, task/fixture identity, acceptance, cost source, evidence seed, secrets, red→green) and link it from the README.
- [ ] Add `--task`, `--model`, `--replicates` and `--plan` to `benchmark/run.py`, emit median and min–max in `summary.json`, add the task-2 fixture and change task, and make `--plan` print 12 cells for 2 models × 2 tasks × 3 replicates.
- [ ] Add `.github/workflows/benchmark.yml`: `workflow_dispatch` only, inputs for models, tasks and replicates, a secret gate that skips cleanly with a notice, and artifact upload; no push or pull-request trigger.
- [ ] Add the README Runs column and the 1-run/directional labels, remove the benchmark-efficiency row from `docs/CONSTRAINTS.md`, and add `eval/coverage-test.sh` to `verify.sh`.

## Verify

ACCEPT: sh eval/coverage-test.sh

Also: `sh verify.sh`; `python benchmark/run.py --plan`; one manual 3×2×2 run with the secret, results attached to the issue.

## Open questions

- (none)
