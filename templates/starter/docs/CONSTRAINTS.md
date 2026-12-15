# Constraints

The floor and the numbers this repo holds itself to. Add a row when a rule becomes enforceable; never weaken a check to make a change pass.

## Floor

- No new suppression comments: ignore, disable, noqa, type-ignore without a reason and an expiry.
- No unimplemented stubs or empty catch blocks.
- No skipped or deleted tests without a reason in the commit message.
- No secrets in source.
- This file is not weakened to make a change pass.

## Enforced with numbers

| Dimension | Rule | Checked by | Runs at |
| --- | --- | --- | --- |
| <dimension> | <rule with a number> | `<command>` | pre-commit, CI |
| verify time | under <n> seconds | `sh verify.sh` | every change |
| dependencies | at most <n> direct dependencies | <command> | pre-commit |

Replace the placeholder rows with the checks this repo actually runs. A check that cannot fail is decoration; delete it or make it fail.

## Measured, not yet enforced

| Metric | Today | Direction |
| --- | --- | --- |
| <metric> | <number> | must not fall |

## Exceptions

| Rule | Path | Reason | Owner | Expires |
| --- | --- | --- | --- | --- |
