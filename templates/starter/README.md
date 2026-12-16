# __PROJECT__

One line on what this does.

## Run it

```text
install:  <command>
dev:      <command>
verify:   sh verify.sh
```

## Before the first push

`scripts/manual-steps.sh` lists the setup no agent can do: remote, branch protection, two-factor, CI secrets, dashboards. Read it and run the steps yourself; executing it changes nothing.

## How work lands here

1. A non-trivial change gets `docs/specs/<slug>.md` with one `ACCEPT:` command.
2. Code follows the golden file in `docs/EXEMPLARS.md`. No row means one question, then `Exemplar: none, asked` in the log before code.
3. `sh verify.sh` is green and the log records each check with its result.
4. A row is promoted only after that change passed verify and review.

## State

`docs/CONTEXT.md` holds terms, `docs/decisions.md` the append-only decisions, `docs/specs/` the specs and logs, `docs/feature-map.md` the features and their proof, `docs/mistakes.md` the mistake gates, `docs/program.md` the feature waves and owned paths, `docs/security.md` the autonomy level and approval list, `docs/CONSTRAINTS.md` the floor and the numbers.
