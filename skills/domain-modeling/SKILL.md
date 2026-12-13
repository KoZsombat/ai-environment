---
name: domain-modeling
description: Sharpen a project's language: challenge terms, write .agents/GLOSSARY.md, record hard-to-reverse decisions as ADRs. Use when naming, discussing architecture, or recording a decision.
---

# domain-modeling

Build and sharpen the project's domain model while you design. This is the active discipline: challenge terms, invent edge cases, and write the glossary and decisions down the moment they crystallise. Merely reading the glossary for vocabulary is a one-line habit; this skill is for changing the model.

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/domain-modeling/SKILL.md), MIT. Changes: state under `.agents/`, no root-level `GLOSSARY.md` or `docs/adr/`, local formats.

## Files

```text
.agents/GLOSSARY.md          one meaning per term
.agents/GLOSSARY-MAP.md      only when the repo has several bounded contexts
.agents/adr/0001-<slug>.md   hard-to-reverse decisions
```

Create lazily: a file appears when there is something to write. Most repos are one context; use a map only when `src/` holds several areas with their own language.

## In a session

- **Challenge conflicts.** "Your glossary defines cancellation as X, but you seem to mean Y. Which?"
- **Sharpen fuzzy words.** "You said account: Customer or User? They are different things."
- **Stress-test with scenarios.** Invent an edge case that forces precision about a boundary.
- **Cross-check the code.** If the code and the words disagree, surface it.
- **Write inline.** Update the glossary as each term resolves; do not batch.

The glossary holds meaning, not implementation. No specs, no scratch notes, no decisions. Format: [GLOSSARY-FORMAT.md](GLOSSARY-FORMAT.md).

## ADRs

Offer one only when all three hold:

1. Hard to reverse: changing your mind later costs something real.
2. Surprising without context: a future reader will ask why.
3. The result of a real trade-off: alternatives existed and you picked one.

Otherwise skip. Format and the test for what qualifies: [ADR-FORMAT.md](ADR-FORMAT.md).

When a decision changes, write a new ADR, list the old approach under Considered Options, delete the old file. Git keeps it.

## Use from other skills

`grill-me` reads the glossary before asking and writes new terms. `tdd` uses glossary words in test names. `code-review` checks the diff against it. `loop` reads it before planning. When a term is resolved mid-build, update the glossary in the same change.

## Output

```text
## Terms     added or changed, with the one meaning
## Avoid     words now banned for that concept
## ADR       path, or none
## Conflict  code vs words, or none
```
