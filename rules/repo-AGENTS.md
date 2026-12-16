# <project>

One line: what it does. Stack: <lang>, <db>, <test runner>.

## Commands

```text
install:  <cmd>
verify:   <cmd>        # typecheck + lint + test + e2e. This is "done".
dev:      <cmd>
```

## Architecture

```text
src/domain   pure logic, no I/O, no imports from src/app
src/app      use cases, may import domain
src/infra    db/http/clients, may import both
```

Gotcha: <one real trap newcomers hit>

## Definition of done

1. The verify command is green, with the output pasted in the report.
2. New behavior has a test that fails without the change.
3. The diff touches only files in the ticket scope.

## Ask before

new dependency · schema change · touching CI · anything outside scope · irreversible or externally visible actions.

## Never

edit tests to pass · commit secrets · suppress a check without a reason and an expiry · raw SQL outside `src/infra`.

## State

- Specs and plans: `docs/specs/`
- Context: `docs/CONTEXT.md`
- Decisions: `docs/decisions.md`
- Mistakes and gates: `docs/mistakes.md`
- Verification: `docs/CONSTRAINTS.md`, `docs/feature-map.md`
- Program: `docs/program.md` (one orchestrator for single or multiple ready features)
- Learning: `learning/`
- Delete a done spec after its PR merges: `sh scripts/prune-specs.sh --delete`.
