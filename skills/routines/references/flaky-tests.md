# Flaky tests

## Trigger

- A test failed then passed on the same revision with no related change.
- A CI retry masked a failure, or a test report shows intermittent failures.

## Run command

Discover the project's test command and the runner's repeat, seed or shuffle options from its manifest scripts, config or CI workflow. Scope it to the flaky test and repeat it a bounded number of times from the project config or a small fixed cap until it reproduces or the cap is reached. Do not add waits.

## Deterministic check

- Reproduce first: the repeated scoped command fails at least once and records the failing seed or iteration.
- After the fix, run the same repeated scoped command and require zero failures, then run the project's declared full check; both must exit 0.
- Exit 0 only when all repeats pass; exit nonzero with the failing repeat count and seed.

## Next step

- Cannot reproduce within the bounded repeats: stop and report the commands, rates and environment; do not guess.
- Reproduced: hand the minimal repro to the diagnosis owner named in Related; do not weaken or skip the test.
- Fix holds: keep the repeat command as the check and report the exit codes.
