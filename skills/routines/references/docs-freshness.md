# Docs freshness

## Trigger

- Code, API, config or workflow changed and docs may describe the old behavior.
- A scheduled docs review, a broken link report or a command in docs that no longer runs.

## Run command

Discover the project's docs check entry point from its scripts, task file or CI workflow. If none exists, extract the commands and paths that the changed docs name and resolve each against the repo's manifest scripts, task entries, config and files. Run each documented command the check covers.

## Deterministic check

- Every documented command resolves to a project entry point and every referenced path exists; the project's docs check or the resolution check returns exit 0, and a failing command or missing path exits nonzero.
- A nonzero exit names the stale doc line, missing path or failing command.
- Run the check on the touched docs and the repo's declared docs command.

## Next step

- Stale claim: update or delete it to match current behavior; do not invent behavior.
- Product intent unclear: stop and report the exact doc line for a decision.
- Exit 0: commit and report the check command and line.
