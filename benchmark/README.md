# Banking app benchmark

Compare plain omp with the installed `ai-environment` rules and skills on one small fullstack task.

- Task: [`TASK.md`](TASK.md) — Next.js + SQLite banking app, accounts, deposit, withdraw, transfer, transaction history, UI, persistence.
- Acceptance: [`acceptance.mjs`](acceptance.mjs) — black-box HTTP checks, a root-page check and a server restart for persistence.
- Runner: [`run.py`](run.py) — fresh temp workspace, one agent session, then build and acceptance.
- Report: [`RESULTS.md`](RESULTS.md) — generated from both `runs/*/metrics.json`.

## Fairness

Both arms get the same `TASK.md`, the same model, the same `omp -p` process and no prior session:

```bash
# vanilla
omp -p --mode json --no-session --auto-approve \
  --no-skills --no-rules --no-context-files "<prompt>"

# ai-environment
omp -p --mode json --no-session --auto-approve "<prompt>"
```

Each arm starts in an empty temp directory containing only `TASK.md`. The agent gets 30 minutes. Build and acceptance run after the agent exits, so they measure the artifact, not the agent's self-report.

## Collect

```bash
python benchmark/run.py --label vanilla --mode vanilla
python benchmark/run.py --label environment --mode environment
python benchmark/report.py
```

The run directory stores:

```text
runs/<label>/
  omp.jsonl.gz         compressed agent event stream, including usage
  omp.stderr.log      agent stderr
  metrics.json        wall time, tokens, cost, build, acceptance, source stats
  acceptance.json     per-check result
  app/                source copy, no node_modules or .next
```

## Metrics

- **Wall time:** agent process start to exit.
- **Tokens and cost:** summed from assistant `message_end` usage events.
- **Turns and tool calls:** `turn_start` and `tool_execution_start` events.
- **Build:** `npm run build` exit and seconds. If the harness build hits a local npm shim, `metrics.build.recheck` records a clean `npm ci && npm run build` with the global npm CLI.
- **Acceptance:** passed checks out of the total in `acceptance.mjs`.
- **Source:** files, lines and bytes excluding `node_modules`, `.next`, `.git` and the SQLite data directory.

## Caveats

One run per arm. Model output is nondeterministic; network installs and native SQLite builds add variance. Treat the numbers as a direction, not a benchmark suite. The acceptance surface is HTTP and the root page, not every UI interaction.
