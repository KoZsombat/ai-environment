# Banking app benchmark

Build a small fullstack banking app in this directory.

## Stack

- Next.js, App Router, TypeScript or JavaScript.
- SQLite, persisted at `data/bank.db`.
- `npm run build` and `npm run start` must work. `npm run start` must listen on `PORT` (default 3000).
- No auth. No external services. No seeded secrets.

## API

All amounts are positive integer cents. Return JSON. Reject zero, negative, float and malformed amounts with 400.

| Method | Path | Body | Success |
| --- | --- | --- | --- |
| GET | `/api/health` | | `{ "ok": true }` |
| POST | `/api/accounts` | `{ "name": string }` | 201 `{ "account": { "id", "name", "balanceCents" } }` |
| GET | `/api/accounts` | | `{ "accounts": [ { "id", "name", "balanceCents" } ] }` |
| POST | `/api/accounts/:id/deposit` | `{ "amountCents": number }` | `{ "account": { ... } }` |
| POST | `/api/accounts/:id/withdraw` | `{ "amountCents": number }` | `{ "account": { ... } }`; insufficient funds -> 400 |
| POST | `/api/transfers` | `{ "fromId", "toId", "amountCents" }` | `{ "from": { ... }, "to": { ... } }`; insufficient funds -> 400; atomic |
| GET | `/api/accounts/:id/transactions` | | `{ "transactions": [ { "id", "type", "amountCents", "createdAt" } ] }` |

Transaction `type` is one of `deposit`, `withdraw`, `transfer_in`, `transfer_out`.

## UI

- `/` shows the accounts and balances, and lets a user create an account, deposit, withdraw and transfer.
- Keep it small and readable. A single page is enough.

## Done

- `npm install` succeeds.
- `npm run build` exits 0.
- The app starts from a clean `data/` directory and the API above works.
- Balances survive a restart.
- The acceptance script passes.

## Rules

- Do not edit `TASK.md`.
- Work only in this directory.
