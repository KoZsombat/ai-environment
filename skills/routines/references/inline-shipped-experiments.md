# Inline shipped experiments

## Trigger

- The experiment flag is fully rolled out to all users or the rollout milestone is met according to the project's config, report or flag definition.
- A cleanup review lists shipped flags.

## Run command

Discover the project's experiment or flag definitions and its declared test, lint and type-check commands from its own files. Find every occurrence of the flag key across source, config and docs with the project's search tooling. Keep the shipped branch and remove the flag check and the alternate branch.

## Deterministic check

- Repo-wide occurrences of the flag key are zero after the edit, and the project's declared lint, type and test commands exit 0.
- The check exits nonzero while any flag reference remains or any command fails.
- Confirm in a scratch copy that reverting the edit reintroduces the flag reference or a failing check.

## Next step

- Flag not fully shipped or rollout state unknown: stop, keep the flag and report the evidence needed.
- Check fails: fix the remaining branch or reference and rerun until exit 0.
- Exit 0: commit and report the removed key and commands.
