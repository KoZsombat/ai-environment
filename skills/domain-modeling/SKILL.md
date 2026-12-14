---
name: domain-modeling
description: Sharpen a project's language in docs/CONTEXT.md and record hard-to-reverse decisions in docs/decisions.md. Use when naming, discussing architecture, or recording a decision.
---

# domain-modeling

Build and sharpen the project's domain model while you design. Challenge terms, invent edge cases, and write the glossary and decisions down the moment they crystallise.

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/domain-modeling/SKILL.md), MIT. Changes: `docs/CONTEXT.md` and append-only `docs/decisions.md`, local formats.

Related: `grill-me` (fallback: read the context yourself before asking), `tdd` (fallback: name tests from the context yourself), `code-review` (fallback: check the diff against the context yourself), `loop` (fallback: read the context yourself before planning), `retro` (fallback: append the decision yourself)

## Files

```text
docs/CONTEXT.md      term, one meaning, and the trap
docs/decisions.md    append-only decision log
```

Create lazily: a file appears when there is something to write. Most repos need one context file.

## In a session

- **Challenge conflicts.** "Your context defines cancellation as X, but you seem to mean Y. Which?"
- **Sharpen fuzzy words.** "You said account: Customer or User? They are different things."
- **Stress-test with scenarios.** Invent an edge case that forces precision about a boundary.
- **Cross-check the code.** If the code and the words disagree, surface it.
- **Write inline.** Update the context file as each term resolves; do not batch.

The context file holds meaning, not implementation. No specs, no scratch notes. Format: [CONTEXT-FORMAT.md](CONTEXT-FORMAT.md).

## Decisions

Record a decision only when all three hold:

1. Hard to reverse: changing your mind later costs something real.
2. Surprising without context: a future reader will ask why.
3. The result of a real trade-off: alternatives existed and you picked one.

Otherwise skip. Append one line per decision: date, decision, why, and the condition that would reopen it. Format: [DECISIONS-FORMAT.md](DECISIONS-FORMAT.md).

Never rewrite an old decision. Append the change and point at the entry it replaces. Git keeps the history.

## Keep it current

Any step that names things reads the context first: the interview, test names, review, planning and a gate change. When a term resolves in one of them, write it here in the same pass.

## Output

```text
## Terms     added or changed, with the one meaning
## Avoid     words now banned for that concept
## Decision  line appended, or none
## Conflict  code vs words, or none
```
