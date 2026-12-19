---
name: security-review
description: Review auth, untrusted input, secrets and data exposure in a change and prove findings with deterministic checks. Use before shipping security-sensitive code.
---

# security-review

One job: find and fix security risks before they ship, then prove the fix with a deterministic check.

> Original to this repo. See `NOTICE.md`.

Related: `verify` (fallback: run the project's checks and the artifact yourself), `code-review` (fallback: read the diff yourself in a separate pass)

## Defaults

- Assume every input from the network, a file, a form, a query, a header or a model is untrusted.
- Secrets never enter source, prompts, logs or test fixtures; redact output.
- Auth and permission decisions live at one boundary, not in each handler; deny by default.
- Data exposure is a security bug even when the feature works.

## Procedure

1. **Name the threat.** Who can reach this change, what can they control, and what can they read, change or trigger? Cover authentication, authorization, untrusted input, secrets and data exposure.
2. **Trace the boundary.** Follow each input to its sink: query, shell, template, filesystem, redirect, parser, response. Check output escaping and least-privilege access.
3. **Check the patterns.** Use [references/checklist.md](references/checklist.md) and run the deterministic scanner `references/security_scan.py <repo>`; a finding names the file and category.
4. **Fix and add a test.** Parameterize queries, escape output, validate at the boundary, remove secrets, narrow permissions. Add the regression check that fails before the fix and passes after.
5. **Report evidence.** List the exact scan/test commands, exit codes, the finding-to-fix mapping and any risk left `unproven` for human review.

## Output

```text
threat     actor, controlled input, protected asset
boundary   input -> sink traced, auth/permission check
findings   file:line, category, fix
checks     command -> exit code
evidence   artifact paths; unproven items named
```
