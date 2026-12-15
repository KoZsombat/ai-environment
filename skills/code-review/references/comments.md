# Comments

> Original to this repo.

A comment earns its place by saying what the code cannot. Review the added and changed comment lines in the diff, not the whole file.

## Checklist

- **Why, not what.** `// retry twice: the vendor 502s on cold start` helps. `// call the function` restates the line and will drift.
- **No commented-out code.** Git keeps the history. A deleted block left in the file is noise the next reader has to date and judge.
- **No stale TODO.** Every `TODO`/`FIXME`/`XXX` names an owner and an expiry or ticket: `// TODO(dana, 2026-03): drop after v3 migration`. An anonymous TODO is a finding.
- **Comment matches the code.** A comment that describes the old behavior is worse than none. Check the hunk it sits on.
- **Public contracts are documented.** Exported functions, types, CLI flags, config keys and endpoints state what they accept, what they return and what they throw. Private helpers do not need a doc block.
- **Delete noise.** Banner rules, changelog notes, author tags, "begin/end" markers and explanations of the language itself are removed, not maintained.
- **No suppression smuggled in.** A comment that justifies ignoring a check is a finding; report the check, do not bless the suppression.

## Standard

The repo's own comment convention wins: read `AGENTS.md`, `CONTRIBUTING.md` or the exemplar file before applying this list. When only a smell is involved, mark it a judgment call, not a hard violation.
