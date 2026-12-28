---
name: audit
description: Audit a repo or artifact at project scale for security, performance, accessibility or data-dependencies; no speculative findings.
---

# audit

One job: audit a repository or artifact at its actual project scale and return a ranked, evidence-backed report. It reads the whole repository or relevant surface, not a diff, and it changes nothing.

> Original to this repo. See `NOTICE.md`.

Related: `code-review` (fallback: read the diff yourself in a separate pass), `security-review` (fallback: trace auth and untrusted input yourself), `verify` (fallback: run the project's checks and the artifact yourself)

## Does not do

- Not diff review: a change review stays with a diff review.
- Not a fix pass: report findings and the proving check; fix only when the user asks.
- Not a generic maturity wishlist: no speculative findings, no future-scale hardening, no aesthetic nitpicks.
- Not penetration testing or runtime load testing: no network call, paid tool or new dependency.

## Scale calibration

Calibrate before any checklist. Read the repo for size (tracked files and surfaces), stage (prototype, single-user, team, production), threat and operability needs, and stated constraints; write the result as `scale`.

Set the finding threshold from that evidence: a finding survives only when it names a concrete failure path and resolving it is needed now at this project's actual scale. A prototype script is not a production service; a static site is not told to add a backend; a single-user tool needs multi-tenant controls only if it actually serves multiple tenants.

Drop speculative hardening, future-scale redesigns, style preferences, roadmap wishes and "could someday" concerns; state the dropped areas under `scope` instead of listing them as findings. Do not invent problems to fill a report. The audit is calibrated to this project, not to the largest project you can imagine.

Zero findings is valid: write `Findings: none` and list what was checked.

## Named audits

Pick the name the user gave and run every named dimension, not a guess at what they meant.

| Name | Reference | Covers |
| --- | --- | --- |
| `security` | [references/security.md](references/security.md) | auth, untrusted input, secrets, data exposure, supply surface |
| `performance` | [references/performance.md](references/performance.md) | hot paths, allocations, repeated work, algorithmic cost, startup |
| `accessibility` | [references/accessibility.md](references/accessibility.md) | semantics, keyboard, contrast, labels, assistive output |
| `data-dependencies` | [references/data-dependencies.md](references/data-dependencies.md) | schema, migrations, retention, dependency risk, lockfiles |

More than one name: run each, keep one ranked report with a dimension column.

With no name, run a general project-scale readiness audit across the relevant dimensions, taking only findings that clear the scale threshold; say which dimensions were checked.

## Procedure

1. **Calibrate scale.** Record `scale` from repo evidence before judging anything.
2. **Scope.** List the tracked files (`git ls-files`), entry points, build and config files, and the whole repository surface for a named audit. Note generated, vendored and fixture paths to skip, and dropped out-of-scale areas. No diff, no guess.
3. **Load the checklist.** Read the named reference or apply the relevant dimensions for a general audit; walk every item and mark each `pass`, `finding`, `not run` or `n/a`.
4. **Trace to evidence.** For each candidate, open the code and record the concrete failure path, severity, `file:line` and cheapest proving command. Run cheap deterministic checks (scanner, typecheck, linter, dependency audit, accessibility engine, benchmark) when the repo has them.
5. **Rank.** Sort by severity then blast radius. Keep only findings with a failure path that are needed now at this project's scale; downgrade, drop or mark out-of-scope the rest and say why.
6. **Report.** Return the report below and name every risk left `unproven` with what would prove it.

## Finding bar

Every finding names: the concrete failure path (who or what triggers it and what breaks), a severity (`critical`, `high`, `medium`, `low`), a `file:line`, the cheapest proving command or test, and why it is needed now at this project's scale. A finding with no failure path, or one that only matters at a future scale, is a question, out-of-scope note or drop; never promote it to fill the report.

## Report

```text
audit      <name|general>, whole-repo, N files
scale      stage, size, risk level, constraints
scope      tracked paths, skipped paths, dropped out-of-scale areas
checks     command -> exit code (or not run: reason)
## Findings  ranked by severity; write "Findings: none" when empty
1. [severity] file:line - title
   failure path: trigger -> code -> result
   needed now: why this project scale needs it resolved
   proving check: command or test
## Unproven risks
- file:line - risk; what would prove it
## Cleared  checked and why it is fine
```
