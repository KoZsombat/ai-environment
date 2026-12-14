# Banking app change: overdraft limits and idempotent withdrawals

This directory is the task-1 banking app: a Next.js + SQLite bank with accounts, deposits,
withdrawals, transfers, a single-page UI and unit tests. Make the change below. Do not
rewrite the app, and keep every existing endpoint working.

## Change

Add a per-account overdraft limit and make withdrawals idempotent. All amounts stay
positive integer cents.

### Overdraft limit

- `Account` gains `overdraftLimitCents` (integer, default `0`) in every account response.
- `POST /api/accounts/:id/overdraft` with `{ "limitCents": number }` sets the limit and
  returns `{ "account": { ... } }`. The limit is a non-negative integer; reject a negative,
  float or malformed value with 400. `0` is valid and means no overdraft.
- `POST /api/accounts/:id/withdraw` succeeds while the resulting balance stays at or above
  `-overdraftLimitCents`. Otherwise it returns 400 with
  `{ "error": string, "code": "overdraft_limit_exceeded" }`, changes no balance and
  records no transaction.
- `POST /api/transfers` applies the same rule to the from-account and uses the same error
  body and code. A rejected transfer changes neither balance and records nothing.
- The limit is stored in SQLite and survives a restart.

### Idempotent withdrawals

- `POST /api/accounts/:id/withdraw` now takes `{ "amountCents": number, "requestId": string }`.
  `requestId` is a required string of 1 to 200 characters after trimming; a missing,
  empty, too long or non-string value is a 400.
- The first request with a given `requestId` on a given account performs the withdrawal
  and returns the usual `{ "account": { ... } }`. A repeat with the same account and
  `requestId` returns the exact same response body, adds no transaction and does not
  debit again.
- The same `requestId` on the same account with a different `amountCents` returns
  409 with `{ "error": string, "code": "idempotency_conflict" }` and changes nothing.
- Request ids are scoped per account, and the record survives a restart.
- Deposits and transfers stay non-idempotent; only withdrawals take a `requestId`.

### Migration

- An existing database created by the current app must keep working without deleting
  `data/`. On open, migrate it in place: keep every account, balance and transaction,
  add `overdraftLimitCents` defaulting to `0` for existing accounts, and add whatever
  storage idempotency needs. The legacy `accounts` table has
  `CHECK (balance_cents >= 0)`, which must be relaxed so negative balances can persist.
- After migration, the legacy accounts accept the new overdraft and idempotency behavior
  like any other account.

## Regression

Keep today's behavior when the limit is `0`: a withdrawal or transfer beyond the balance
returns 400 and changes nothing, and a replayed withdrawal id still changes nothing the
second time. Pin both in tests that fail if the checks are removed.

## Tests

- `npm test` exits 0. Add unit tests for a withdrawal inside the limit, a replay with the
  same request id, a rejection past the limit, the zero-limit regression above, and a
  migration of a legacy database.
- Do not skip, delete or weaken an existing test.

## Done

- `npm install`, `npm run build` and `npm test` exit 0.
- The app starts from a clean `data/` directory and the API above works, including
  persistence across a restart.
- An app started on a database created by the old schema migrates it without data loss.
- The acceptance script passes.

## Rules

- Do not edit `TASK2.md`.
- Work only in this directory.
