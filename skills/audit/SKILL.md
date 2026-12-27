---
name: audit
description: Run whole-repo audits: security, performance, accessibility, data-dependencies, with ranked evidence and proven checks.
---

# audit

One job: run a named whole-repo audit and return a ranked, evidence-backed report. It reads the whole repository, not a diff, and it changes nothing.

> Original to this repo. See `NOTICE.md`.

Related: `code-review` (fallback: read the diff yourself in a separate pass), `security-review` (fallback: trace auth and untrusted input yourself), `verify` (fallback: run the project's checks and the artifact yourself)

## Does not do

- Not diff review: a change review stays with a diff review.
- Not a fix pass: report findings and the proving check; fix only when the user asks.
- Not penetration testing or runtime load testing: no network call, paid tool or new dependency.

## Named audits

Pick the name the user gave; run every named dimension, not a guess at what they meant.

| Name | Reference | Covers |
| --- | --- | --- |
| `security` | [references/security.md](references/security.md) | auth, untrusted input, secrets, data exposure, supply surface |
| `performance` | [references/performance.md](references/performance.md) | hot paths, allocations, repeated work, algorithmic cost, startup |
| `accessibility` | [references/accessibility.md](references/accessibility.md) | semantics, keyboard, contrast, labels, assistive output |
| `data-dependencies` | [references/data-dependencies.md](references/data-dependencies.md) | schema, migrations, retention, dependency risk, lockfiles |

More than one name: run each, keep one ranked report with a dimension column.

## Procedure

1. **Scope the repo.** List the tracked files (`git ls-files`), the entry points, build and config files. Note generated, vendored and fixture paths to skip. No diff, no guess: the audit covers the whole tree.
2. **Load the checklist.** Read the named reference and walk every item; mark each `pass`, `finding`, `not run` or `n/a`.
3. **Trace to evidence.** For each candidate, open the code and record the concrete failure path, severity, `file:line`, and the cheapest proving command. Run cheap deterministic checks (scanner, typecheck, linter, dependency audit, accessibility engine, benchmark) when the repo has them.
4. **Rank.** Sort by severity then blast radius. Keep only findings with a failure path; downgrade or drop the rest and say why.
5. **Report.** Return the ranked report below and name every risk left `unproven` with what would prove it.

## Finding bar

Every finding names: the concrete failure path (who or what triggers it and what breaks), a severity (`critical`, `high`, `medium`, `low`), a `file:line`, and the cheapest proving command or test. A finding with no failure path is downgraded to a question or dropped with the reason.

## Report

```text
audit      <name>, whole repo, N files
scope      tracked paths, skipped paths
checks     command -> exit code (or not run: reason)
## Findings  ranked by severity
1. [severity] file:line - title
   failure path: trigger -> code -> result
   proving check: command or test
## Unproven risks
- file:line - risk; what would prove it
## Cleared  checked and why it is fine
```
