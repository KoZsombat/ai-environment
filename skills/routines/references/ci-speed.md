# CI speed

## Trigger

- CI wall time crosses the project's budget or a slow-pipeline report arrives.
- A scheduled speed review or a cache or step change promises faster CI.

## Run command

Discover the CI entry point from the project's CI workflow and its equivalent local command from manifest scripts or task files. Run the same command before and after the change on the same environment and capture duration per job or step from the project's own timing output or CI logs.

## Deterministic check

- Record the baseline duration before the edit.
- After the edit, the same command exits 0 and the recorded wall time is lower than the baseline; a failing check or a slower time exits nonzero.
- Keep the command, inputs and environment identical for both runs and report both numbers.

## Next step

- No measurable baseline or high variance: repeat a bounded number of times and report the range; stop if still unstable.
- Slower or failing: revert the change and name the slowest step.
- Faster with exit 0: commit and report the baseline, result and command.
