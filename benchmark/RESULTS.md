# Banking app benchmark

Same task, same model, fresh sessions. One arm is plain omp; the other has the installed ai-environment rules and skills.

| Metric | Vanilla omp | ai-environment | Change |
| --- | --- | --- | --- |
| Wall time (s) | 334.5 | 320.2 | -4.3% |
| Turns | 55 | 56 | +1.8% |
| Tool calls | 67 | 70 | +4.5% |
| Input tokens | 75037 | 56583 | -24.6% |
| Output tokens | 29630 | 30604 | +3.3% |
| Cache read tokens | 2727040 | 1955584 | -28.3% |
| Total tokens | 2831707 | 2042771 | -27.9% |
| Cost (USD) | 0.037215 | 0.032717 | -12.1% |
| Build exit | 0 | 0 | n/a |
| Build time (s) | 9 | 4.5 | -50.0% |
| Acceptance | 12/12 | 12/12 | - |
| Source files | 17 | 19 | +11.8% |
| Source lines | 2211 | 2664 | +20.5% |
| Source bytes | 68983 | 79339 | +15.0% |

## Acceptance checks

| Check | Vanilla omp | ai-environment |
| --- | --- | --- |
| health | PASS | PASS |
| create account | PASS | PASS |
| list accounts | PASS | PASS |
| deposit | PASS | PASS |
| withdraw | PASS | PASS |
| reject overdraft | PASS | PASS |
| create second account | PASS | PASS |
| transfer | PASS | PASS |
| reject overdraft transfer | PASS | PASS |
| transactions | PASS | PASS |
| ui | PASS | PASS |
| persistence | PASS | PASS |

## Read

Both arms built and passed all 12 acceptance checks. The ai-environment arm used about 28% fewer total tokens and 12% less cost for a 4% shorter wall time, with 20% more source lines. The gap is context efficiency, not a missing feature: the vanilla arm explored more and carried more cache-read context for the same result.

Neither app added its own test files; both rely on the task's external acceptance checks. The environment app adds a `next.config.ts` with `serverExternalPackages` for `node:sqlite` and a max-balance guard; the vanilla app is more compact but uses the same SQLite transaction pattern.

Caveats: one run per arm, model nondeterminism, and the acceptance surface is HTTP plus the root page. The vanilla build number is a clean `npm ci && npm run build` recheck because the agent-run build hit a local npm shim in the harness; both builds exit 0.


## Raw data

- Vanilla omp: `runs/vanilla/metrics.json`, `runs/vanilla/omp.jsonl.gz`, `runs/vanilla/acceptance.json`, `runs/vanilla/app/`
- ai-environment: `runs/environment/metrics.json`, `runs/environment/omp.jsonl.gz`, `runs/environment/acceptance.json`, `runs/environment/app/`

## Method

- Both start from an empty temp directory with only `TASK.md`.
- Both use `omp -p --mode json --no-session --auto-approve` and the same model.
- Vanilla adds `--no-skills --no-rules --no-context-files`.
- Tokens and cost are summed from assistant `message_end` usage events.
- Build and acceptance run after the agent exits, in the same workspace.
- Acceptance is black-box HTTP plus a server restart for persistence.
- Raw `omp.jsonl` event streams are gzip-compressed in `runs/*/omp.jsonl.gz`.
