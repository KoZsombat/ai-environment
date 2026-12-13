# ADR format

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/domain-modeling/ADR-FORMAT.md), MIT.

ADRs live in `.agents/adr/` as `0001-slug.md`, `0002-slug.md`. Create the directory lazily, when the first ADR is needed.

```md
# {Short title of the decision}

{1-3 sentences: the context, what we decided, and why.}
```

That is the whole format. An ADR can be one paragraph. The value is recording that a decision was made and why, not filling sections.

## Optional sections

Only when they earn their place:

- **Considered options:** rejected alternatives worth remembering.
- **Consequences:** non-obvious downstream effects.

## When a decision changes

The code stays the source of truth for what the app does. An ADR adds why. When the code moves on, write a new ADR, list the old approach under Considered Options with why it was dropped, and delete the old file. Git keeps it. Delete any ADR that now fails the bar.

## Numbering

Scan the directory for the highest number and increment.

## What qualifies

- Architectural shape: monorepo, event-sourced write model, read model in one store.
- Integration between contexts: domain events instead of synchronous calls.
- Technology with lock-in: database, message bus, auth provider, deploy target. Not every library.
- Boundary and scope: which context owns which data. The explicit no-s matter as much.
- A deliberate deviation from the obvious path, so the next reader does not "fix" it.
- Constraints not visible in the code: compliance, latency contracts, a partner API.
- A rejected alternative whose rejection is non-obvious, so it is not proposed again next quarter.

## What does not qualify

An easy-to-reverse choice: you will just reverse it. An unsurprising one: nobody will wonder. A decision with no real alternative: there is nothing to record beyond "we did the obvious thing".
