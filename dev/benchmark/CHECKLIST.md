# Benchmark publication checklist

Every row is a gate. A row without evidence means **no number is published**. Quote a number
only with its run count, and only as a direction, never as a single delta.

Run the benchmark from a manual job or locally; never from `sh verify.sh`, which stays
offline and deterministic. The matrix is 3 replicates × 2 models × 2 tasks = 12 cells, and
each cell runs both arms on the same task text, fixture and harness.

| # | Rule | Check | Evidence to attach |
| --- | --- | --- | --- |
| 1 | Runs | At least 3 replicates per arm; `summary.json` reports median and min–max for every metric. | `python3 -c 'import json;d=json.load(open("dev/benchmark/runs/task2-both/summary.json"));assert d["replicates"]>=3;assert all({"median","min","max"}<=set(v) for v in d["summary"].values())'` |
| 2 | Model match | Every run in an arm reports one non-empty model; both arms use the same model. A two-model matrix uses two families from `models.md`. | `python3 -c 'import json;d=json.load(open("dev/benchmark/runs/task2-both/summary.json"));m={r["reportedModel"] for r in d["runs"]};assert len(m)==1 and d["model"] in m'` |
| 3 | Task and fixture identity | Both arms ran the same task text and the same fixture. Task 1 is `dev/benchmark/TASK.md`; task 2 is `dev/benchmark/fixtures/task2/` with `TASK2.md`. | `summary.json` carries `taskHash` and `fixtureHash`; `git hash-object dev/benchmark/TASK.md dev/benchmark/fixtures/task2/TASK2.md` recorded in the run note; `python dev/benchmark/run.py --plan` prints 12 cells |
| 4 | Acceptance | Every replicate's `acceptance.json` has `ok: true`, and the arm summary counts all of them as passes. | `python3 -c 'import json;d=json.load(open("dev/benchmark/runs/task2-both/summary.json"));assert d["acceptance"]["passes"]==d["acceptance"]["total"]==d["replicates"]'` and `grep -q '"ok": true' dev/benchmark/runs/task2-both/replicate-1/acceptance.json`; `python dev/benchmark/report.py <vanilla-dir> <environment-dir>` shows both arms' pass rates next to median wall time and tokens |
| 5 | Cost source | Tokens and cost are summed from the omp event stream in `metrics.json`; never estimated. A provider that reports no cost is written as unavailable, not `$0`. | `grep -q '"usage"' dev/benchmark/runs/task2-both/replicate-1/metrics.json`; cost line in the run note |
| 6 | Evidence seed | Screenshots and API state come from seeded or fake data; no real names, emails, customer data or secrets on screen. | `grep -rInE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' dev/benchmark/runs` prints nothing |
| 7 | Secrets | No key, token or environment value in committed artifacts or the README. | `grep -rInE 'sk-[A-Za-z0-9]{16,}\|API_KEY=\|token=' dev/benchmark README.md docs` prints nothing |
| 8 | Red → green | The task-2 acceptance suite fails on the untouched fixture and passes on a reference solution, and the zero-limit, replay-idempotency and legacy-migration checks each fail when their check is reverted. | Record the command and output tail in the run note under `dev/benchmark/runs/` |
| 9 | Publication | The number is labelled with its run count and "directional", this checklist is linked, and the workflow stayed manual (`workflow_dispatch` only, not a required check). | README table row with `Runs` column; `.github/workflows/benchmark.yml` |
| 10 | Guards | Task 1 starts from only `TASK.md`; the environment arm loads only the installed kit skills; `summary.json` records `guards.overbuild`, and a true flag is disclosed next to the number, never hidden. | `python3 -c 'import json;d=json.load(open("dev/benchmark/runs/task1-deepseek-both/summary.json"));assert "guards" in d and "overbuild" in d["guards"]'`; `grep -q '"skillReads"' dev/benchmark/runs/task2-deepseek-both/environment/replicate-1/metrics.json` |

## When a row fails

Fix the run, not the checklist. Never delete a row, weaken a check or lower the replicate
count to publish sooner. A failed row means the number stays unpublished and the run note
says which row failed.
