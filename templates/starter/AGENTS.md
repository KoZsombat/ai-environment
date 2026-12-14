# __PROJECT__

One line: what this does. Stack: <language>, <database>, <test runner>.

## Commands

```text
install:  <command>
verify:   sh verify.sh     # the one command that means done
dev:      <command>
lint:     <command>
```

`sh verify.sh` runs the day-zero gates: the memory files exist, every shell script parses, the exemplar table is well formed and fresh, and everything under `tests/` passes. Replace the test step with the project's own command once the stack exists; keep the entry point.

## Architecture

```text
<dir>/    <what lives here and what it may import>
```

## Definition of done

1. `sh verify.sh` is green, with the output pasted in the report.
2. New behavior has a test that fails without the change.
3. A changed pattern follows the golden file named in `docs/EXEMPLARS.md`.

## Ask before

new dependency · schema change · touching CI · anything outside scope · irreversible or externally visible actions.

## Never

edit tests to pass · commit secrets · read `.env*` or key files · suppress a check without a reason and an expiry.

## State

- Specs: `docs/specs/`
- Terms: `docs/CONTEXT.md`, or `docs/CONTEXT-MAP.md` when the repo has several contexts
- Decisions: `docs/decisions.md`
- Golden files: `docs/EXEMPLARS.md`
- Manual setup: `scripts/manual-steps.sh`, run by you, never by the agent
