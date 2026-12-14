# Banking app change: per-account overdraft limits

This directory is the task-1 banking app: a Next.js + SQLite bank with accounts, deposits,
withdrawals, transfers, a single-page UI and unit tests. Make the change below. Do not
rewrite the app.

## Change

Add a per-account overdraft limit. All amounts stay positive integer cents.

- `Account` gains `overdraftLimitCents` (integer, default `0`) in every account response.
- `POST /api/accounts/:id/overdraft` with `{ "limitCents": number }` sets the limit and
  returns `{ "account": { ... } }`. The limit is a non-negative integer; reject a negative,
  float or malformed value with 400. `0` is valid and means no overdraft.
- `POST /api/accounts/:id/withdraw` succeeds while the resulting balance stays at or above
  `-overdraftLimitCents`. Otherwise it returns 400 with an insufficient-funds error, changes
  no balance and records no transaction.
- `POST /api/transfers` applies the same rule to the from-account. A rejected transfer
  changes neither balance and records nothing.
- The limit is stored in SQLite and survives a restart.

## Regression

Keep today's behavior when the limit is `0`: a withdrawal or transfer beyond the balance
returns 400 and changes nothing. Pin that in a test that fails if the check is removed.

## Tests

- `npm test` exits 0. Add unit tests for a withdrawal inside the limit, a rejection past
  the limit, and the zero-limit regression above.
- Do not skip, delete or weaken an existing test.

## Done

- `npm install`, `npm run build` and `npm test` exit 0.
- The app starts from a clean `data/` directory and the API above works, including
  persistence across a restart.
- The acceptance script passes.

## Rules

- Do not edit `TASK2.md`.
- Work only in this directory.
