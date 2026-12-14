# CONTEXT.md format

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/domain-modeling/GLOSSARY-FORMAT.md), MIT.

```md
# Context

One or two sentences on what this project is and why it exists.

| term | means | trap |
| --- | --- | --- |
| posting | one job ad, deduped by (company, title, location) | re-posts change the URL, not the key |
| tag | free-text label, lowercased | "JS" and "javascript" must normalise |
| customer | a person or organization that places an order | not the same as a user account |
```

## Rules

- **Three columns only.** Definition and the trap that catches people.
- **Be opinionated.** When several words exist for one concept, pick one and name the others in the trap column.
- **Keep definitions tight.** One sentence. Define what it is, not what it does.
- **Only domain terms.** General programming concepts do not belong, however often the project uses them.
- **One line per term.** If a term needs a paragraph, it is a decision, not vocabulary.
- **Write for the next session.** It will read this cold, mid-task.

## Several contexts

Most repos have one `docs/CONTEXT.md`. When the repo has several bounded contexts, give each its own file and map the paths in `docs/CONTEXT-MAP.md`, one row per boundary:

```text
| path | context file | why |
| --- | --- | --- |
| services/ordering | services/ordering/CONTEXT.md | ordering owns placements |
| services/billing | services/billing/CONTEXT.md | billing has its own words |
```

The longest matching path wins, the map supersedes `docs/CONTEXT.md`, and `sh scripts/context-for.sh <path>` resolves one (the starter ships the script). A missing or stale row is a warning, not a blocked build.

In a small repo that keeps one file, add a section per context and name the boundary:

```md
## Ordering

| term | means | trap |
| --- | --- | --- |

## Billing

| term | means | trap |
| --- | --- | --- |

## Relationships

- Ordering emits `OrderPlaced`; Billing consumes it to invoice.
```
