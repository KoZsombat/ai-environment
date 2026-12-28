---
name: tdd
description: Build features or fix bugs test-first in vertical slices at agreed seams. Use for red-green-refactor, integration tests or locking behavior.
---

# tdd

TDD is the red -> green loop. This skill makes that loop produce tests worth keeping: what a good test is, where it goes, the anti-patterns, and the rules of the loop. Every section applies on every cycle.

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/tdd/SKILL.md), MIT. Changes: no `codebase-design` dependency, local `docs/CONTEXT.md`, language-neutral examples.

Related: `principles` (fallback: reason in deep-module terms yourself), `code-review` (fallback: do the refactor in a separate review pass), `ponytail` (fallback: keep to the smallest complete change yourself)

Read the context so test names match the project's domain language: the longest matching row in `docs/CONTEXT-MAP.md` when it exists, otherwise `docs/CONTEXT.md`.

Read `docs/EXEMPLARS.md` only when the slice adds or changes a pattern, and only that pattern's row: mirror the golden file's seam and naming. Record `Exemplar: <pattern> -> <file>` in the output block. No row means one question before you invent a shape, then `Exemplar: none, asked`. A rename or a one-line fix needs neither read.

## What a good test is

A test verifies behavior through a public interface, not implementation detail. Code can change entirely; the test should not. A good test reads like a specification: "user can check out with a valid cart" tells you the capability exists and survives a refactor.

See [tests.md](references/tests.md) for examples and [mocking.md](references/mocking.md) for boundaries.

## Seams: where tests go

A **seam** is the public boundary where you observe behavior without reaching inside. Tests live at seams, never against internals.

**Test only at pre-agreed seams.** Before writing a test, write down the seams and confirm them with the user. No test at an unconfirmed seam. You cannot test everything; agreeing the seams up front puts effort on the critical paths instead of every edge case.

Ask: "What is the public interface, and which seams should we test?" Give each seam one line on what it catches and what it misses.

When the interface shape is itself in question, reason in deep-module terms (a module hides a design decision behind a small interface), then bring the seam choice back to the user.

## Anti-patterns

- **Implementation-coupled:** mocks internal collaborators, tests private methods, or verifies through a side channel. The tell: the test breaks on a refactor while behavior is unchanged.
- **Tautological:** the assertion recomputes the expected value the way the code does, so it passes by construction. Expected values come from an independent source: a known literal, a worked example, the spec.
- **Mock drift:** a boundary mock returns or raises what the real dependency never would. Take its behavior from a recorded response, the dependency's docs or types, or a contract test.
- **Horizontal slicing:** all tests first, then all implementation. It tests imagined behavior and locks in test structure before you understand the implementation. Work in vertical slices: one test, one implementation, repeat. Each test is a tracer bullet that responds to the last cycle.

## Rules of the loop

- **Red before green.** Write the failing test first, then only enough code to pass it.
- **One slice at a time.** One seam, one test, one minimal implementation.
- **Refactoring is not part of the loop.** It belongs to the review step.
- **Pin old behavior before you change it.** Existing behavior gets a committed characterization test before the edit, boundary-only mocks, and a settled signature. See [characterize.md](references/characterize.md).
- **No test at an unconfirmed seam.** If no correct seam exists, say so; that is a design finding, not a reason to fake a test.

## Output

```text
## Exemplar  pattern -> golden file, or "none, asked"
## Seam      public interface under test
## Red       test name, command, failing output
## Green     minimal change, command, passing output
## Next      next slice, or "none"
```
