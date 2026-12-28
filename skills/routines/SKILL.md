---
name: routines
description: Pick one bounded maintenance routine with a trigger, discovered run command and deterministic check. Use for dead code, fuzzing, flaky tests, CI speed or docs freshness.
---

# routines

Run one maintenance chore per invocation. Pick the routine whose trigger matches, discover the command from the project, run it, and require the deterministic check to exit 0 before reporting done.

> Original to this repo. The catalog reuses the owners named in Related instead of restating their procedures.

Related: `verify` (fallback: run the project's own checks and real artifact yourself), `diagnosing-bugs` (fallback: build a tight red-capable loop yourself), `retro` (fallback: add the strongest gate directly), `code-review` (fallback: review the diff in a separate pass)

## Choose one routine

| Routine | Use when | Reference |
| --- | --- | --- |
| Dead-code deletion | A symbol, file, dependency or flag has no callers | [dead-code-deletion.md](references/dead-code-deletion.md) |
| Fuzz crashes | A crash report, untrusted input or scheduled fuzzing review | [fuzz-crashes.md](references/fuzz-crashes.md) |
| Inline shipped experiments | An experiment flag is fully rolled out and only one branch ships | [inline-shipped-experiments.md](references/inline-shipped-experiments.md) |
| Flaky tests | A test fails and passes on the same revision | [flaky-tests.md](references/flaky-tests.md) |
| CI speed | Pipeline wall time crosses a budget or review date | [ci-speed.md](references/ci-speed.md) |
| Bundle size | Shipped output crosses its size budget | [bundle-size.md](references/bundle-size.md) |
| Docs freshness | Code, API, config or workflow changed and docs may be stale | [docs-freshness.md](references/docs-freshness.md) |

`etc.` keeps the door open for one more reference when a chore repeats; never add a second skill.

## Discover the command

Read the project's own command sources first: package manifest scripts, build or task files, CI workflow and contributing docs. Use the project's declared entry point for the routine, scoped to the touched path when the tool supports it. Never paste an invented command from memory. If no project command exists, stop and name the missing script in one line; do not run an ad hoc stack command.

## Prove it

Run the discovered command. The deterministic check must exit 0 on success; a nonzero exit fails the routine and names the next step from the reference. Record the command, exit code and the key output line. If the check cannot run, report `not run` and why. Do not retry until green or weaken a check.

Reuse the Related owners when the routine reaches their job: verification ladder, bug diagnosis, a repetition worth a gate, or a diff review. Do not copy their procedures here.

## Report

```text
## Routine   <name and reference>
## Trigger   observable condition that fired
## Command   discovered project command, exit code
## Check     deterministic check, exit code, key line
## Next      next step or done
```

Stop after the chosen routine. Do not chain another routine unless asked.
