# Fuzz crashes

## Trigger

- A crash or hang report arrives from production, a fuzz corpus or an untrusted input surface.
- A scheduled fuzzing review covers parsers, APIs or file handling.

## Run command

Discover the project's fuzz, property or test runner from its manifest scripts, task file or CI workflow, plus any existing corpus or seed directory. Run the target with a bounded time or iteration budget and keep the crashing input. If no fuzz entry point exists, stop and name the closest existing property or unit seam; do not invent a fuzzer.

## Deterministic check

- Minimise the crashing input and add it as a fixture or regression test through the project's own test command.
- Before the fix the scoped test fails. After the fix the scoped test and the project's declared check exit 0 on every repeat.
- The check exits 0 with the saved input path; it exits nonzero with the failing input path and reproduction command.

## Next step

- Scoped test still fails: keep the fixture and hand the minimal repro to the diagnosis owner named in Related.
- No fuzz entry point: report the missing target and the existing seam, then stop.
- Fix holds: commit the fixture and report the commands and exit codes.
