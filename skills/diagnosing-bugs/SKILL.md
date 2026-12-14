---
name: diagnosing-bugs
description: Diagnose a hard bug or regression with a tight red-capable loop, minimise, hypothesise, instrument, fix, and add a regression test. Use on a failure, flake, or surprise.
---

# diagnosing-bugs

A discipline for hard bugs. Skip a phase only when you can justify it in one line.

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/diagnosing-bugs/SKILL.md), MIT. Changes: no bundled HITL script, local `docs/CONTEXT.md`, regression test written first.

Related: `tdd` (fallback: write the failing test first yourself)

## Redact

Redact every secret first: write `<REDACTED>`. Build loops against environment variables so the credential stays out of what you show. Captured artifacts can carry auth headers: quote only the lines with signal. If redaction leaves too little to diagnose, say so and ask.

## Phase 1: Build a feedback loop

This is the skill. Everything else is mechanical. A **tight** pass/fail signal that goes red on this bug will lead you to the cause. No amount of staring at code replaces it.

Ways to construct one, roughly in order:

1. Failing test at a seam that reaches the bug: unit, integration, end to end.
2. A `curl` or HTTP script against a running dev server.
3. A CLI invocation with a fixture input, diffing stdout against a known-good snapshot.
4. A headless browser script that drives the UI and asserts on DOM, console or network.
5. Replay a captured trace, payload or event log through the code path.
6. A throwaway harness that runs the minimal subset of the system.
7. A property or fuzz loop for "sometimes wrong output".
8. A bisection harness so `git bisect run` can find the change.
9. A differential loop: same input through old vs new, or two configs.
10. A scripted human loop, last resort. The human clicks; the script captures the result.

### Tighten it

Treat the loop as a product:

- Faster: cache setup, skip unrelated init, narrow the test.
- Sharper: assert the specific symptom, not "did not crash".
- More deterministic: pin time, seed randomness, isolate the filesystem, freeze the network.

A 30-second flaky loop is barely better than none; a 2-second deterministic one is a superpower.

### Non-deterministic bugs

The goal is a higher reproduction rate, not a clean repro. Loop the trigger 100 times, parallelise, add stress, narrow the timing window. A 50% flake is debuggable; 1% is not. Raise the rate until it is.

### Completion criterion

Phase 1 is done when one command, already run at least once, is:

- **Red-capable:** drives the bug path and asserts the user's exact symptom.
- **Deterministic:** same verdict every run, or a pinned high reproduction rate.
- **Fast:** seconds, not minutes.
- **Agent-runnable:** unattended; a human only through a script.

If you are reading code to build a theory before this command exists, stop. That is the exact failure this skill prevents. No red-capable command, no Phase 2.

## Phase 2: Reproduce and minimise

Run the loop and watch it go red. Confirm it is the user's failure, not a nearby one, and capture the exact symptom.

Then shrink the repro: cut inputs, callers, config, data and steps one at a time, re-running after each cut. Keep only what is load-bearing. Done when removing any remaining element makes the loop go green. The minimal repro becomes the regression test.

## Phase 3: Hypothesise

Write 3 to 5 ranked hypotheses before testing any. Each must be falsifiable:

> "If X is the cause, then changing Y will make the bug disappear; changing Z will make it worse."

If you cannot state the prediction, discard or sharpen the hypothesis. Show the ranked list to the user before testing; they often re-rank it in one sentence. Do not block if they are away.

## Phase 4: Instrument

Each probe maps to one prediction. Change one variable at a time.

1. Debugger or REPL inspection first.
2. Targeted logs at the boundaries that distinguish hypotheses.
3. Never "log everything and grep".

Tag every debug log with a unique prefix, e.g. `[DEBUG-a4f2]`, so cleanup is one grep.

**Performance:** logs are usually wrong. Establish a baseline (timing harness, profiler, query plan), then bisect. Measure first, fix second.

## Phase 5: Fix and regression test

Write the regression test before the fix, but only at a **correct seam**: one that exercises the real bug pattern as it occurs at the call site. A too-shallow test gives false confidence. Write the failing test first at that seam.

If no correct seam exists, that is the finding: the architecture is preventing the bug from being locked down. Report it.

If a seam exists:

1. Turn the minimal repro into a failing test.
2. Watch it fail for the right reason.
3. Apply the smallest fix.
4. Watch it pass.
5. Re-run the Phase 1 loop against the original scenario.

## Phase 6: Cleanup

- [ ] Original repro no longer reproduces.
- [ ] Regression test passes, or the missing seam is documented.
- [ ] All `[DEBUG-...]` instrumentation removed.
- [ ] Throwaway prototypes deleted.
- [ ] The correct hypothesis is stated in the commit or PR, so the next debugger learns.

## Output

```text
## Loop      one command, red output
## Cause     file:line and mechanism
## Fix       files, smallest change
## Test      name, fails before, passes after
## Verify    command, exit code
```
