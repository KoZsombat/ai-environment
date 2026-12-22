# __PROJECT__

One line: what this does. Stack: <language>, <database>, <test runner>.

## Commands

```text
install:  <command>
verify:   sh verify.sh     # the one command that means done
dev:      <command>
lint:     <command>
```

`sh verify.sh` runs the day-zero gates: the memory files exist, every shell script parses, the exemplar table is well formed and fresh, the mistake table, feature map and program gates run, and everything under `tests/` passes. Replace the test step with the project's own command once the stack exists; keep the entry point.

## Architecture

```text
<dir>/    <what lives here and what it may import>
```

Boundary rules: each top-level directory is a boundary. A module may import only from its own directory and the shared layer named above, never from a sibling directory. Shared code lives in one designed place, never copied between features. A boundary violation fails review and CI; fix the design, not the import.

## Taking an issue

1. Read `AGENTS.md`, `docs/CONTEXT.md`, `docs/decisions.md`, `docs/feature-map.md` and the spec; `docs/program.md` names the row, wave and owned paths.
2. Confirm the spec has `Status: ready` and an `ACCEPT:` command, and that `sh scripts/program-check.sh` passes before dispatch.
3. Work in your own branch and worktree and touch only your owned paths. If the fix needs more, stop and ask the orchestrator to update the spec and program table first.
4. Write the failing test first at the agreed seam, make it pass, and run the spec's `ACCEPT:` command plus the `verify:` checks. Never edit tests to pass.
5. Report `PASS`, `ISSUES` or `BLOCKED` with `file:line` and command evidence; update your own spec log and report the row change to the orchestrator, which owns `docs/program.md`. Stop at human gates.

## Program and orchestrator

The main thread is the orchestrator for one or many ready features; a single feature is a one-row program. State includes `docs/program.md`, the feature map in `docs/feature-map.md` and mistakes and gates in `docs/mistakes.md`. Run `sh scripts/program-check.sh` before every dispatch. Order work in waves; same-wave owned paths must not overlap, and rows move from `queued` to `done` as each feature lands. The parent owns integration and the build/test lease; each worker stays on its own branch and worktree and never widens owned paths or edits another worktree.

## Definition of done

1. `sh verify.sh` is green, with the output pasted in the report.
2. New behavior has a test that fails without the change.
3. A changed pattern follows the golden file named in `docs/EXEMPLARS.md`.

## Ask before

new dependency · schema change · touching CI · anything outside scope · irreversible or externally visible actions.

## Never

edit tests to pass · widen owned paths or edit another worktree · commit secrets · read `.env*` (except `.env.example`) or key files · suppress a check without a reason and an expiry.

## Autonomy

Default `autonomy: L1`. L0 read-only; L1 reversible edits and tests; L2 commits and branches;
L3 push and PR; L4 merge, release and deploy, which stays human.

```text
autonomy: L1
roots: .
network: deny
secrets: env
```

The host guard enforces what it can; this file declares the intent. Raise the level only after a
clean checkpoint and a green `sh verify.sh`.

## State

- Specs: `docs/specs/`
- Terms: `docs/CONTEXT.md`, or `docs/CONTEXT-MAP.md` when the repo has several contexts
- Decisions: `docs/decisions.md`
- Golden files: `docs/EXEMPLARS.md`
- Feature map: `docs/feature-map.md`
- Mistakes and gates: `docs/mistakes.md`
- Program: `docs/program.md`
- Manual setup: `scripts/manual-steps.sh`, run by you, never by the agent
