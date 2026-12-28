# Dead-code deletion

## Trigger

- A review, report or build warns that a symbol, file, dependency or flag has no callers.
- A caller migration is complete and the old entry point remains.
- A scheduled cleanup names dead code from the repo's own tooling or docs.

## Run command

Discover the project's dead-code, lint or type-check entry point from its manifest scripts, task file or CI workflow. Run it on the full repo or the candidate path using the project's declared command. If no project command exists, stop and name the missing script.

Capture repo-wide references to the candidate with the project's own search and test tooling before editing.

## Deterministic check

- The candidate has zero references outside its definition and tests, and the project's declared lint, type and test commands all exit 0.
- Prove removal: the same check passes on the fixed tree and fails or reports the symbol when the deletion is reverted in a scratch copy.
- The routine fails on any nonzero exit.

## Next step

- Check fails because a caller remains: restore or keep the candidate and report the caller path.
- Public API, dynamic lookup or external consumer: do not delete; record why and stop.
- All checks exit 0: commit the deletion and report each command and exit code.
