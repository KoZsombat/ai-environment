# usage --json

Status: done

## Problem

`scripts/usage.sh` prints a text line. Callers that need structured data must parse it.

## Outcome

`sh scripts/usage.sh --json <log>` prints exactly one JSON object and exits 0:

`{"tokens":455,"cost":0.003000,"wall":6.000}`

for the checked-in fixture `tests/fixtures/usage-log.jsonl`. Stdin works with `-`:
`sh scripts/usage.sh --json - < tests/fixtures/usage-log.jsonl` prints the same line.

The existing text mode is unchanged.

## Contract

- One line with a trailing newline. Exact key order: `tokens`, `cost`, `wall`.
- `tokens` is an integer with no decimal point.
- `cost` has exactly six decimal places.
- `wall` has exactly three decimal places.
- `--json` with two paths exits 2 with a usage message on stderr.
- `--json` on a malformed log exits 1 with a malformed message on stderr.
- `--json` on a missing file exits 2 and names the file.

## Non-goals

- No new fields, no pretty printing, no change to the text output, no new dependencies.

## Verify

ACCEPT: sh tests/usage-test.sh
