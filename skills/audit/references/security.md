# Security audit checklist

Whole-repo security audit. Use the diff-level security review for a specific change. Each finding carries failure path, severity, `file:line` and proving check.

## Authentication and authorization
- Every protected entry point checks identity and permission; deny by default.
- One boundary owns the permission decision; no per-handler drift.
- Tokens, sessions and keys expire, rotate and are stored least-privileged.
- Internal IDs and secrets stay out of URLs, logs, errors and responses.

## Untrusted input
- Network, file, form, query, header and model inputs are validated and bounded at the boundary.
- Queries are parameterized; shell calls use argument arrays; paths and redirects are allowlisted.
- Output is escaped for its sink: markup, template, shell, filesystem.
- Parsers bound size, depth and time; no unsafe deserialization.

## Secrets and data exposure
- No keys, passwords, tokens or private keys in source, tests, fixtures or config.
- Responses and errors return the least data; stack traces stay server-side.
- Logs redact secrets and personal data; backups and exports have access control.

## Supply surface
- Dependency versions are pinned and lockfiles committed; no unvetted source.
- Build and CI scripts do not execute untrusted input from forks or issues.

## Proving checks
- Run the repo's secret scanner, dependency audit and static analysis; record command and exit code.
- A finding is proven by a failing fixture, a minimal repro or a traced input-to-sink path, not by reading alone.
- Anything unproven is listed with the check that would prove it.
