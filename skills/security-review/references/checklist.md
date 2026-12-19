# Security review checklist

Use with `security_scan.py`. Each item names what to check and the proof a change needs.

## Authentication and authorization
- Every protected route/socket/command checks the session or token.
- Deny by default; one boundary owns the permission decision.
- No secrets, tokens or internal IDs in URLs, logs, errors or client state.

## Untrusted input and injection
- Inputs parsed and validated at the boundary; length and type bounded.
- Database queries parameterized, never concatenated.
- Shell calls use argument arrays, never `shell=True` with input.
- HTML/templates escape output; raw HTML sinks are named and justified.
- Redirects and file paths allowlisted; no `../` traversal.

## Secrets and data exposure
- No keys, passwords, tokens or private keys in source, tests or fixtures.
- Responses and errors return least data; stack traces stay server-side.
- Logs redact secrets and personal data.

## Evidence
- A bad fixture fails the scanner/test with a named category.
- The fixed fixture passes and a regression test locks the fix.
- Any rule that cannot run is listed `not run` with the reason.
