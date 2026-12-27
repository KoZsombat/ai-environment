# Data and dependencies audit checklist

Whole-repo audit of stored data, schema and third-party dependencies. No network call required; use lockfiles, manifests and local tools. Each finding carries failure path, severity, `file:line` and proving check.

## Data model and storage
- Schema constraints match the invariants the code assumes (nullability, uniqueness, bounds).
- Migrations are reversible or forward-safe; deployed code reads old and new shapes during rollout.
- Queries avoid unbounded scans; indexes back the access patterns in code.
- Ownership, retention and deletion paths exist for every stored personal or sensitive field.

## Data flow and exposure
- Data is validated at write boundaries and encoded for each read sink.
- Backups, exports and logs follow the same access rules as the primary store.
- Test and fixture data is synthetic or redacted, never copied production secrets.

## Dependencies
- Lockfiles and manifests are committed and pinned; no unvetted source or floating major.
- Unused, duplicate or abandoned dependencies are named for removal.
- Dependency audit reports vulnerabilities with severity; no high or critical left unexplained.
- Build, install and update scripts do not run remote input.

## Proving checks
- Run the repo's dependency audit, schema check and migration test; record command and exit code.
- A finding names `file:line`, failure path, severity and the cheapest command, query plan or test that proves it.
- Anything unproven is listed with the check that would prove it.
