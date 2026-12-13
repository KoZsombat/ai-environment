# decisions.md format

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/domain-modeling/ADR-FORMAT.md), MIT.

Append-only. One line per decision, newest last:

```text
2026-12-13  chose SQLite FTS over Postgres ts_rank  because true BM25, 100 docs
            revisit if: corpus > 50k rows or we need joins
```

Four fields:

| field | question |
| --- | --- |
| date | when was this decided |
| decision | what did we choose |
| why | what made it the better trade-off |
| revisit if | what condition would reopen it |

## Rules

- Never edit or delete an old line. Append a new one and name the line it replaces.
- A decision with no real alternative is not a decision. Skip it.
- Keep it to one or two lines. The code stays the source of truth for what the app does.
- If a decision changes policy, add the gate that now enforces it to `docs/mistakes.md`.

## What qualifies

- Architectural shape: monorepo, event-sourced write model, one read store.
- Integration between contexts: events instead of synchronous calls.
- Technology with lock-in: database, message bus, auth provider, deploy target.
- Boundary and scope: which context owns which data. The explicit no-s matter.
- A deliberate deviation from the obvious path, so the next reader does not "fix" it.
- Constraints not visible in the code: compliance, latency contracts, a partner API.
