# Orchestration

The main agent is the orchestrator for a single ready feature and for several at once. One spec still runs the same path: validate owned paths, dispatch workers, integrate the result. Parallel workers make a coordinator mandatory; they do not replace one.

## Program state

One session can carry several ready specs. Record them in `docs/program.md`:

```markdown
| feature | spec | wave | owned paths | status |
| --- | --- | --- | --- | --- |
| export-csv | docs/specs/export-csv.md | 1 | src/reports/export.py, tests/test_export.py | queued |
```

Statuses: `queued`, `running`, `review`, `done`, `blocked`, `human`. Owned paths are comma-separated repo-relative files or directories. Run `sh scripts/program-check.sh` before dispatch; when the repo lacks it, copy this skill's `references/program-check.sh` to `scripts/program-check.sh` (the starter ships it). It rejects a missing spec, a spec without `ACCEPT:`, a spec not ready or done, duplicate features, and same-wave owned-path overlap, including a file inside another feature's directory. A single feature is a one-row program.

Waves run in path order: dependencies first, no shared owned paths in the same wave, high-risk items early. Mark migrations, auth, payments and data deletion `one-way`; those never run without human approval.

## Main thread and workers

- **Main thread (orchestrator):** reads the specs and plan sketches, validates ownership, composes briefs, assigns subagents or child sessions, grants the build/test lease, resolves disputes, integrates branches, reviews the combined diff against each spec, updates `docs/program.md` and logs, and stops at human gates.
- **Subagents (same workspace):** read-only exploration, source lookup and review; test authoring only when it writes to a separate isolated output named in the brief. They return summaries with `file:line`, commands and evidence; raw output stays in the worker.
- **Child sessions (own branch and worktree):** one per mutating slice or feature when the host supports worktrees. Each gets a branch `<id>-<slug>` and worktree, starts from a kickoff brief, and reports `PASS`, `ISSUES` or `BLOCKED` with evidence. Waves of children run in parallel; the orchestrator integrates them.

Every brief is standalone and names: spec path, plan sketch, owned paths, interfaces, explicit out-of-scope, acceptance command, `verify:` commands, build-lease rule, model role when the host exposes it, and report format. Say "do not touch" explicitly for other active work; an implied boundary can be crossed.

## Parallel test and code writing

- Use blind test authorship: a test author derives checks from the spec and seam contract only, and a different context implements. Freeze check hashes before implementation; resolve disputes against the spec, never by editing checks. If two model families are unavailable, run test-first instead and say so.
- Exploration runs in parallel; mutation stays close to the orchestrator when that keeps strategy coherent and conflicts recoverable. Keep owned paths disjoint for parallel writers.
- Do not run two writers on the same file unless the spec names a merge owner and contract. A worker never widens scope, edits another feature's paths, or edits another session's worktree. A broken rule is reported, not repaired unilaterally.

## One build/test lease

Concurrent agents can stall one machine by building or running suites at once. The orchestrator owns one heavy build/test lease and a queue. Workers do cheap checks inside their slice and ask before a full build or suite. A denied lease means the worker does something else useful; the orchestrator does not eagerly run full suites. Implementation and review proceed in waves; the lease gates heavy work.

## Context and cost

- Agents spend far more effort reading and searching than editing; keep orientation cheap with a stable prefix context and small, complete briefs.
- Keep raw output in the worker; bring summaries and `file:line` to the main thread. Record decisions with evidence and reversibility in each spec log.
- Put state on disk (`docs/program.md`, specs, logs, decisions) so any worker or resumed session can re-orient by running the cheap check first.
- Record per-worker model role, token and wall numbers when the host exposes them; write `not measured` when it does not. Never estimate.

## Closing a wave

1. Each worker returns the evidence its brief named; missing evidence is not a pass.
2. The orchestrator re-hashes frozen checks, integrates the branch, and runs the feature's `ACCEPT:` and project checks.
3. Update `docs/program.md` and the feature log. Review the combined diff before the next wave.
4. A worker that hits a human gate stops there. At handoff, print the ready issues, the program state and the one next command.
