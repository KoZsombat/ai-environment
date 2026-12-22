# Program: one or many features in one session

The main thread is the orchestrator whether one spec or several are ready. One feature is a one-row program; it still follows this path.

## State

Record the program in `docs/program.md`:

```markdown
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| export-csv | docs/specs/export-csv.md | 1 | src/reports/export.py, tests/test_export.py | queued |
```

Statuses: `queued`, `running`, `review`, `done`, `blocked`, `human`. Owned paths are comma-separated repo-relative files or directories. Run `sh scripts/program-check.sh` when present before every dispatch. It fails on: a missing spec, a spec without an `ACCEPT:` line, a spec not `Status: ready` or `done`, a duplicate feature name, and two rows in the same wave whose owned paths overlap (including one path inside another). Copy this skill's `references/program-check.sh` to the project's `scripts/program-check.sh` when it is missing; the starter already ships it.

## Dispatch protocol

1. Read every ready spec (`Status: ready`), its plan sketch and the program table. Fix the table first; never dispatch against a malformed program.
2. Order waves by dependency; a wave has no shared owned paths. Mark migrations, auth, payments and data deletion `one-way`; those wait for a human before dispatch.
3. Main thread composes one standalone brief per ready task: spec path, plan sketch, owned paths, interfaces, explicit out-of-scope, acceptance command, `verify:` commands, report format (`PASS`, `ISSUES`, `BLOCKED` with evidence), and the build-lease rule.
4. For 2+ independent ready tasks in a wave, dispatch them concurrently with `swarm`: one worker per ready task, each on its own branch and worktree when the host supports worktrees; never serial 1-1 subagent handoffs one after another. A single task builds test-first with `tdd` in the main thread. Dispatch read-only exploration and review subagents together.
5. Parent owns integration: grant one heavy build/test lease at a time, resolve disputes against the spec, integrate branches, re-hash frozen checks, and run each feature's acceptance and project checks. A worker never edits another's worktree, widens scope or merges.
6. After each task update the feature log (`decision | evidence | reversible?`, `## Resume`, cost) and the program row. A feature is `done` only when `ACCEPT:` exits 0 and `verify` passes. Review the combined diff before the next wave.
7. Stop at human gates. Hand off with the program state and one next command. Cleanup after merge is asked, never assumed.

## Lease

One lease for heavy builds and suites. Workers ask the orchestrator; a denial means do other useful work. Full suites and live verification belong to the orchestrator or an approved lease holder. Cheap static checks inside the slice are always allowed.

## If scope grows

If a worker or feature needs to leave its owned paths, stop and update the spec and program table first. Do not silently widen scope or start a second feature in the same worktree.
