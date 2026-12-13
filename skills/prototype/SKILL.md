---
name: prototype
description: Build a throwaway prototype to answer a design question: a logic or state demo, or several UI variants. Use when the direction is unclear.
---

# prototype

A prototype is throwaway code that answers a question. The question decides the shape.

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/prototype/SKILL.md), MIT. Changes: no issue tracker, generic framework instructions, local decision capture.

## Pick a branch

- **"Does this logic or state model feel right?"** Read [LOGIC.md](LOGIC.md). Build a single self-contained HTML demo with a pure reducer or state machine.
- **"What should this look like?"** Read [UI.md](UI.md). Build 3 radically different UI variants behind one switch.

If the question is genuinely ambiguous and the user is away, default to the branch that matches the surrounding code (backend module -> logic, page or component -> UI) and state the assumption at the top.

## Rules for both

1. **Throwaway from day one.** Name it so a casual reader sees it is a prototype. Put it near the code it will inform, not in a new top-level structure.
2. **Trivial to run.** One command from the project's task runner for UI, or one double-clickable HTML file for logic.
3. **No persistence by default.** State lives in memory. Persistence is what the prototype is checking, not something it depends on.
4. **Skip polish.** No tests, no error handling beyond runnable, no abstractions.
5. **Surface the state.** After every action or variant switch, show the full relevant state so the user sees what changed.
6. **Capture the answer.** Record the verdict and the question it settled. Fold the validated decision into the real code and delete the losing options.

## Output

```text
## Question   what the prototype must settle
## Branch     logic | UI
## Options    1..N, one line each, screenshot or file path
## Answer     the decision and why
## Cleanup    files and routes removed
```

## Rules

- Never merge prototype code into production without a spec, a test and a review.
- No new dependency for a prototype without asking; use what is installed.
- A prototype you cannot delete in one command is too coupled.
