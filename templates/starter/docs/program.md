# Program

The main agent is the orchestrator for one or many ready features. Record each ready feature in this table; a single feature is a one-row program and uses the same path.

| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |

Statuses: queued, running, review, done, blocked, human. Owned paths are comma-separated repo-relative files or directories; same-wave rows must not overlap. Run `sh scripts/program-check.sh` before every dispatch.
