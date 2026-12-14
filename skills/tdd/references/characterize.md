# Characterizing existing behavior

> Original to this repo.

Use this before changing code that already works. The change's description is a guess about today; the code is the fact. Pin the fact in a test before you edit.

## 1. Pin today's behavior, in its own commit

Write a test that asserts the current exact output at the seam you are about to change: the literal value, including the awkward shape nobody designed. Run it and watch it pass.

Commit the characterization test alone, and say in the message that it changes no behavior. Then commit the behavior change. The history is the proof: the test lands in its own commit before the behavior change, so a regression cannot be shipped as a feature and `git log` answers "what moved before we touched it". A characterization test and the edit in one commit defeats the point.

The test stays after the change. When the change intentionally alters the pinned behavior, update the assertion in the change commit and say so; never delete the test.

## 2. Mock only at system boundaries

Real code, real collaborators, through the public interface. Mock at a system boundary only: an external service, the clock, randomness, sometimes the file system. Never mock the module under test or an internal collaborator — the test then proves the mock, not the behavior. See [mocking.md](mocking.md) for the boundary list and how to design for substitution.

## 3. Settle the shape before code crosses a boundary

A change that adds a parameter, returns a new type or moves a responsibility across a function or module boundary carries a design decision. Decide it before writing the implementation:

- **The signature:** names, parameter order, required or optional, error or empty result.
- **The module shape:** what the caller imports, and what stays private.

Write the intended signature and interface into the characterization test's seam — the test calls the new shape — then implement behind it. Discovering the shape while writing the implementation turns the test into a description of whatever got built, and the boundary moves again at every later edit.

## Output

```text
## Pinned     test name, commit, exact output asserted
## Boundary   what is mocked, and why it is a system boundary
## Shape      signature and module boundary settled before implementation
```
