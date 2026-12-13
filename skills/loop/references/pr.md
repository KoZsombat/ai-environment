# PR body

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/pr/SKILL.md), MIT. The PR shape credits Dex Horthy / Humanlayer's `show-me` skill, as noted upstream. Changes: local verify gate, no runtime assumptions.

Run `verify` first. A PR body describes proof, not hope.

```markdown
## Summary

<the smallest diagram, diff sketch or tree that makes the change clear>

## Evidence

- **Before:** <screenshot, output, failing test>
  **After:** <screenshot, output, passing test>

## Merge Danger

**Door:** <one-way or two-way>

**Blast Radius:** <one word>

<optional: what could break, and the rollback>
```

## Summary

Pick the smallest view that makes the point. Match the shape to the change:

- logic: pseudocode
- control flow: call tree
- UI: component tree with the state and boundaries that matter
- refactor: shallow file tree or a `diff`
- sequence or data flow: Mermaid

Keep only the lines needed to answer the reviewer's current question.

## Evidence

Show before and after. Screenshots are strongest for visual changes. Test output, console output or a `curl` response is strong for behavior. Name the command that produced it.

## Merge Danger

A one-way door is hard to reverse: destructive data changes, a public API, a migration, a deploy. A two-way door can be rolled back cheaply. Name the blast radius: auth, data, API, UI, cost, consumers.

## Rules

- Do not paste the diff as the summary; show the shape.
- Do not claim a check passed that did not run.
- Do not include secrets, tokens or personal data.
- One PR, one concern. If the diff mixes concerns, propose a split first.
