---
name: retro
description: Turn repeated agent mistakes into the strongest gate: architecture, type, lint, test, then docs. Use after a session, correction or long run.
---

# retro

Assume every contributor is an agent that sees only the files it opened, copies the nearest example, and takes the shortest path that compiles. Change the repo so the next agent cannot make the mistake.

> Adapted from [pstack `correct`](https://github.com/cursor/plugins/blob/67f6abcbeaa4b549c30f7fd7074424b3f747dcab/pstack/skills/correct/SKILL.md) and [`no-prose`](https://github.com/cursor/plugins/blob/67f6abcbeaa4b549c30f7fd7074424b3f747dcab/pstack/skills/no-prose/SKILL.md), MIT, (c) Lauren Tan, and [mattpocock/skills `retro`](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/retro/SKILL.md), MIT. Changes: one skill, local state, no eval-harness requirement.

## 1. Find the mistake classes

Read the session, recent commits, reverts, review comments, and comments that explain workarounds. Group the mistakes into classes. A class counts once it has happened twice.

## 2. Fix each class at the highest level that works

1. **Architecture.** Give each piece of state one owner and each task one supported way. Hide internals so the wrong import fails. Delete the old way and the dead code an agent would copy.
2. **Types or a check.** Make the bad state unrepresentable. Otherwise add a lint or CI check whose error names the replacement, in [enforce.md](references/enforce.md): detection, the rule template, the replay proof and the ratchet. If the pattern is already common, fail only when a change adds more.
3. **A test.** Fix or delete any test that passes while the behavior it checks breaks, or fails when only internals change.
4. **Docs or agent rules, last, and only for judgment calls.** Nothing fails when an agent skips them.

Prefer a deterministic gate over another prose line every time. A checker the agent can silence is weaker than a type or an architecture change.

## 3. Prove it

Fix the most frequent classes now, one commit each. Prove each new check fails on a real past mistake, then passes on the fixed code: reverse-apply the bad diff in a scratch copy and require a non-zero exit, then require zero on the fixed tree. Run the same command locally and in CI. Record the class in `docs/mistakes.md` with its replay-proof command and an `eval` value: every new active agent-behavior row adds a case to `eval/cases.jsonl` with its deterministic offline check, or records `no-eval: <reason>`; a row without one is rejected.

Exceptions go on the offending line with a reason, an expiry date, and an owner.

## 4. Audit agent-facing prose

For agent-facing text in scope:

- Delete claims that restate code, types, package scripts, or a check that already exists.
- Replace mechanically enforceable claims with a type, a lint whose message names the fix, or a test. Prove the check fails on a real violation, then delete the prose beside it.
- Keep operational, security and policy rules until real enforcing code exists.
- Keep judgment calls in on-demand skills or path-scoped rules, not in an always-loaded file.

Do not run a blinded ablation experiment by default; that needs replicates and a grader. Use one only when the user asks whether a doc earns its tokens. Otherwise prune by the rules above and report the byte change.

## 5. Reflect after a finished task

After each finished task, spend one step on what the task taught. Propose at most three skill or rule edits: a gate for an unrecorded class, a rule replacing a prose reminder, or a deletion of a rule its class made obsolete. Name the file and line, apply nothing, and wait for approval. Proposals are advisory; only an approved edit is committed.

Do not run an ablation to justify a proposal unless the user asks whether the doc earns its tokens. Ablation needs replicates and a grader, and a single run proves nothing.

## 6. Keep the rule table

Keep one table in `AGENTS.md` pairing each rule with what enforces it. Add a rule only with its gate. Drop a rule once its mistake cannot happen.

## 7. Route the lesson after choosing the gate

Classify the lesson before you edit, then follow its path:

- **Agent behavior** (a rule an agent skipped, a doc it misread, a skill step it invented): fix the instruction where the agent reads it. Add or reword the step in the owning `SKILL.md`, or add or update a reference file it links. Then add or update the test that would catch the regression: a check in `tests/`, a line in the reference check, or a case in the skill test suite. Also add a case to `eval/cases.jsonl` with its deterministic offline check, or record `no-eval: <reason>` in `docs/mistakes.md` when no eval can run. A skill edit without a check is a proposal, not a gate.
- **Code behavior** (a bug, a broken test, a wrong default): stay on the gate ladder in step 2. Architecture, then types or lint, then a test, then docs.

Route to exactly one owner file. Do not restate the same rule in both a skill and `AGENTS.md`; the skill holds agent behavior, `AGENTS.md` holds the repo rule it points to. Name the file, the line and the check in the `## Route` output line so the next agent can verify the edit landed.

## Output

```text
## Classes   each with evidence, the level chosen, why a higher level failed
## Gates     file, command, replay proof, baseline, fails-before / proves-after
## Record    docs/mistakes.md rows added or dropped, active rows with their eval case id or no-eval reason
## Reflect   proposals, approved or waiting
## Prose     deleted, converted, kept
## Table     rules added or dropped
## Route     lesson class, owning file and line, check added or updated
```
