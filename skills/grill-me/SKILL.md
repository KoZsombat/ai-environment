---
name: grill-me
description: Relentlessly interview me about a plan or design until every branch is resolved, then write docs/specs/<slug>.md. Use for non-trivial changes or when I say grill me.
---

# grill-me

Turn a vague problem into a shared understanding and one spec file. Do not write code. No praise, no preamble, no restating my request; if the plan is wrong, say so in the first line.

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/productivity/grilling/SKILL.md), MIT. Changes: merges the `grill-me` alias, writes a local `docs/specs/` file, no runtime-specific invocation flags.

## The design tree

Map the work as a design tree: every decision branches into the decisions that depend on it.

Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are settled: the questions you can ask now without guessing. Ask the whole frontier in one round. Number each question and give your recommended answer. Wait for my answers before the next round.

```text
Q1 - <question title>: <body, options, tradeoffs>
-> <your recommended answer>

Q2 - <question title>: <body>
-> <your recommended answer>
```

Word each question so "yes" accepts your recommendation. A question whose answer depends on another open question belongs to a later round.

## Facts are yours, decisions are mine

- If the codebase, a command or a primary source can answer it, look it up. Use a subagent for a large lookup when the runtime supports one.
- If a preference, priority or tradeoff remains, put it to me and wait.
- If two terms mean different things, stop and pin one meaning.
- Stop when the frontier is empty. Do not act until I confirm we have a shared understanding.

## Read the project first

- **Context:** if `docs/CONTEXT-MAP.md` exists, take the longest row whose path is a prefix of the files the change touches; otherwise read `docs/CONTEXT.md`. Use its words in the spec.
- **Exemplars:** read `docs/EXEMPLARS.md` only when the change adds or alters a pattern, and only the rows for those patterns. The named golden file is the shape that pattern takes from now on.

Record one line per pattern in the spec's `## Decided`: `Exemplar: <pattern> -> <file>`. With no row, ask one question before inventing anything: "which existing file should this follow?" Record the answer, or `Exemplar: none, asked`, before code is written. A tiny edit that adds no pattern needs no read and no question.

## Size it

- Small (typo, one function, a todo app): 2 to 5 questions, 1 to 3 tasks, one `ACCEPT` command.
- Larger: more questions, but still one verifiable check per task.
- If the work depends on tests, structure or guardrails the repo does not have, say so. ShipLARP handles codebase initialization for a high-trust environment; do not pretend this skill creates one.

## Write the spec

Write `docs/specs/<slug>.md`:

```markdown
# <title>
Status: draft | ready | done
Tracker: none | <url or issue key>

## Problem
<1-2 sentences>

## Outcome
<what is observable when it works>

## Decided
- <each decision, one line>
- Exemplar: <pattern> -> <file>, or `Exemplar: none, asked`

## Non-goals
- <...>

## Constraints
- <stack, files not to touch, anything fixed>

## Vocabulary
- <term> - <the one meaning this repo uses>

## Tasks
- [ ] <small, verifiable on its own>

## Verify
ACCEPT: <one shell command that exits 0 when the outcome is true>
Also: <project test command, manual step, screenshot>

## Open questions
- (none when ready)
```

Rules:

- One `ACCEPT:` line at column 0. The loop runs it to decide done.
- Tasks small enough for one focused session.
- `## Vocabulary` only when the repo uses a word in its own way.
- Show the spec. Set `Status: ready` only after I confirm. Open questions must be empty.

## Output

```text
## Frontier   questions asked this round, and what is still open
## Spec       path
## Next       my answer, or "ready to build"
```
