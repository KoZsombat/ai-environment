# T0 log

## Task

Eval harness: scripted `turns`, per-case `fixture` overlay, logging `gh` stub,
`forbid` commands, transcript artifacts, questions-first e5, selftest proof.

## Files

- `eval/run.py` — turn loop, fixture overlay, `eval/bin` on `PATH`, `EVAL_TOOL_LOG`, forbid gates, `eval/.artifacts/<id>.md` transcript.
- `eval/bin/gh` — logging offline stub.
- `eval/cases.jsonl` — e5 becomes two turns with turn and case forbids.
- `eval/fake-agent.py` — questions-first e5 reply, `gh issue list` call, `FAKE_AGENT_EARLY_WRITE` regression mode.
- `eval/fixture-e5/docs/CONTEXT.md` — per-case fixture marker.
- `eval/selftest.sh` — green e5, red e1, red early-writer e5, transcript/log/fixture assertions.
- `.gitignore` — `eval/.artifacts/`.
- `README.md` — one line on turns, fixtures, forbids, artifacts, stub.

## Checks

- `sh eval/selftest.sh` -> exit 0, all four phases ok.
- `sh verify.sh` -> exit 0, 174 skills checks passed, install-test ok, eval phases ok, agent-lab ok, 15/15 node tests.
- `sh eval/run.sh --list` -> five cases.
- Manual: `eval/.artifacts/e5.md` has `## turn 1`, `## turn 2`, fixture marker `docs/CONTEXT.md`, `gh issue list` tool call, `PASS` verdict.

## Next

Review panel, then merge in orchestrator order.
