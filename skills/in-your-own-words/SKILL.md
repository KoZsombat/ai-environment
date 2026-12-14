---
name: in-your-own-words
description: Restate the user's goal and problem in plain language before a spec or code. Use at the start of a non-trivial change.
---

# in-your-own-words

Restate in your own words what you think the user's goal is and what problem they are trying to solve. One short paragraph: who it is for, what should change, what stays the same, and what done looks like in user terms. Show it and ask "is this right?"; wait. No spec, no code and no file edits before a yes.

> Adapted from [pstack](https://github.com/cursor/plugins/blob/67f6abcbeaa4b549c30f7fd7074424b3f747dcab/pstack/skills/in-your-own-words/SKILL.md), MIT, (c) Lauren Tan. Changes: runtime-neutral invocation, a plain restatement and a yes gate before the spec.

## Rules

- Keep it under eight lines; no implementation, file list, praise or plan.
- If the user says you missed it, restate once with the correction; do not defend.
- Look up a fact if the restatement needs one; ask if it needs a preference.
- A tiny edit that needs no spec needs no restatement.

Related: `grill-me` (fallback: ask the two questions yourself), `loop` (fallback: put the restatement in the spec's Problem line)
