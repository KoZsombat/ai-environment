# Quality bar

> Adapted from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/blob/57d90c8b288b6d87787e6451f24af6e095ef4488/skills/constraint-driven-development/SKILL.md), MIT, (c) Addy Osmani. Changes: reference under `code-review`, portable commands, no stack-specific install table.

A green build proves the tests passed. It does not prove the bar stayed where it was. Agents take the cheapest road to green: move a threshold, skip a test, add a suppression, leave a stub. Check the diff for those moves.

## The bar file

Keep `docs/CONSTRAINTS.md` in the repo. A change to it shows up in review, where it belongs.

```md
# Constraints

Last reviewed: YYYY-MM-DD

## Floor

- No new suppression comments: ignore, disable, noqa, type-ignore.
- No unimplemented stubs: throw "not implemented", empty catch.
- No skipped or deleted tests without a reason in the commit message.
- No secrets in source.
- This file is not weakened to make a change pass.

## Enforced with numbers

| Dimension | Rule | Checked by | Runs at |
| --- | --- | --- | --- |
| Types | zero errors | the project's typecheck | every edit |
| Lint | zero errors from the project config | the project's lint | every edit |
| Coverage | changed lines >= 80% | the project's coverage + diff | task end, CI |
| Security | nothing high or above | the project's scanner | CI |
| Performance | the chosen budget | the project's benchmark | CI |

## Measured, not yet enforced

| Metric | Today | Direction |
| --- | --- | --- |
| project coverage | 62% | must not fall |

## Exceptions

| Rule | Path | Reason | Owner | Expires |
```

Every enforced row names the command that produces the verdict. A dimension with a number and no command is an aspiration.

## Guard the bar in the diff

Check these five moves, using `git diff` and the bar's state at the merge base:

1. **The threshold moved.** A budget lowered, a severity dropped, a check removed from the fast stage.
2. **A test got easier.** A skip added, a test file deleted, assertions pulled out of a test that stayed.
3. **A checker got silenced.** New ignore/disable comments. Give special attention to coverage ignores, mutation disables and scanner allows: each switches off a check you rely on.
4. **Work is unfinished.** A stub that throws, an empty catch that turns failure into silence, a TODO where the implementation should be.
5. **An exception appeared.** A new row in the exceptions table nobody discussed.

Tightening the bar should be silent. Loosening it should be loud.

## Code slop

Deleting code is review work. A diff can pass every check and still leave the tree heavier. Check for:

- **Dead or unused code:** a function, branch, parameter or export nothing reaches. Delete it, or the caller it was meant for.
- **Commented-out blocks:** code kept as a note. Version control already holds it; delete it. Keep a comment that explains why.
- **Duplicated helpers:** a second copy of a shape that already exists. Call the existing one.
- **Speculative abstraction:** hooks, options, interfaces and layers for needs the spec does not have. Cut back to the current requirement.
- **Narrating comments:** lines that restate what the code says. Delete them; spend the comment on the reason.

Ask whether the diff could be smaller without losing behavior the spec asks for. If yes, it is not finished.

## Rank the checks

Ask of each: can the agent make it pass by writing code that does not work?

- **External:** a browser measurement, an accessibility engine, a vulnerability database. The agent cannot argue with these.
- **Project:** lint rules and layer boundaries. A human owns the file.
- **Suite:** the project's own tests. Most useful, and the only genuinely circular one.

A bar made only of the third kind is worth less than one with an outside opinion. Prefer at least one external check.

## When there is no number

Do not invent a target the codebase fails today. Record today's value and refuse to get worse. A ratchet needs no argument and catches the regression that matters.

## Finding bar

Every finding carries four fields. A missing failure path means downgrade to a question or drop with the reason.

- **Failure path:** the concrete input or event, the code it reaches and the broken result.
- **Severity:** `critical`, `high`, `medium` or `low`, from impact and reach, not tone.
- **Location:** `file:line` for the code to change.
- **Proving check:** the cheapest command, test or repro that fails before the fix and passes after.

## Review output

Add to `code-review`'s evidence findings:

```text
## Bar        unchanged | tightened | weakened (list the move and file:line)
## Findings   severity, file:line, failure path, proving check; dropped ones and why
## Slop       deletions made, or the dead weight left and why
## Checks     floor, types, lint, tests: ran or missing
## Exceptions new rows, owners, expiry
```
