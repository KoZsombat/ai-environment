---
name: agent-lab
description: Generate a small traceable agent loop with allowlisted tools, budgets and schema-checked arguments. Use when a repo needs a hand-built agent lab or a teachable trace.
---

# agent-lab

Build the loop by hand, not with a framework. The lab proves you can read any framework afterwards: one model call, three tools, three budgets, one trace.

> Original to this repo. The shape follows the agent-lab brief supplied with this repo.

Related: `create-verification-skill` (fallback: write the verify command by hand from the test runner)

## Inputs

- Target repo and its non-interactive verify command.
- The root the agent may touch. Everything else must fail before execution.
- Model endpoint, model name and API key variable. Never write the key into a file.
- Three real tasks over the repo's own notes or data.

## Procedure

1. Inspect the repo: verify command, notes directory, language and existing tests. If there is no verify command, write one by hand that runs the project's tests and exits non-zero on failure.
2. Write `agent-lab/run.py` from [references/loop.py](references/loop.py). Keep it standard-library only and under 300 lines.
3. Set the allowlist to one resolved root. Reject any path outside it before a tool runs.
4. Define three tools: `read(path)`, `search(query)`, `write_note(text, source)`. The citation is a required argument, so an uncited note is not representable.
5. Add `finish(evidence)`. It runs the verify command and returns the evidence; it never returns a summary alone.
6. Set budgets for steps, tokens and wall clock. On any budget, stop and escalate with the trace; do not retry harder.
7. Schema-check every tool argument before dispatch. A wrong shape is a failed step, not a model retry.
8. Append every step to `trace.jsonl`: step number, tool, args, result, tokens.
9. Run the three tasks. Log each failure with its trace line and fix it at the strongest layer: schema, allowlist or budget. Prose is the last resort.
10. Re-run and record what changed.

## Output

```text
## Lab        path
## Tools      read, search, write_note, finish
## Gates      allowlist, schema, source, budgets
## Runs       3 tasks: result and trace line
## Fixes      failure -> layer -> evidence
```

## Rules

- No agent framework, no hidden retries, no silent fallback.
- The model never supplies a path that bypasses `checked_path`.
- `write_note` without a source fails. Do not relax this to make a task pass.
- Stop on budget, done-criteria or a human decision. Never on "the agent says done".
- Keep the trace. A failure you cannot point at in a trace is a guess.

Run [references/selftest.py](references/selftest.py) to prove the loop with a deterministic mock model.
