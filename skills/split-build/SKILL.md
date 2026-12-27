---
name: split-build
description: Build with two different agents: one writes the code, the other writes every test and static check from the spec alone. Use when self-written tests would hide a misunderstanding.
---

# split-build

One agent writes the code. A different agent writes every test, lint rule and static check, from the spec and the seam contract only. Neither role sees the other's work while deriving its own.

"Passes" then means code written without the tests satisfies tests written without the code. An implementer that writes its own checks can define success around what it happened to build.

Roles: `test-author`, `implementer`.

The roles run on **different model families** (`models.md` Build panel): the test author on the review family (Claude/Anthropic), the implementer on the code family (DeepSeek). One family for both roles shares the blind spot the split exists to remove. Both roles are `diversity_required: true`; resolution follows `docs/dispatch.md` (beside the installed loop skill in a target repo; at the root here), and each role's model and family prints before spawning. If fewer than two families resolve, refuse before spawning: print `refused: diversity_required, <n> family/families`, do not run a same-family split, and build test-first instead.

> Original to this repo. The split follows separation-of-duties practice: the party that produces work does not decide whether it is correct.

Related: `grill-me` (fallback: run the interview yourself before writing the spec), `loop` (fallback: keep the spec and task state by hand), `code-review` (fallback: read the diff yourself after the build), `verify` (fallback: run the project's checks yourself from a clean state), `tdd` (fallback: build test-first yourself when the split is unavailable)

## Does not do

- Not a spec: the interview and the spec own the contract.
- Not review: review reads the diff; this skill only builds.
- Not final proof: the verification step runs the artifact from a clean state.

## 1. Freeze the contract

Read `docs/specs/<slug>.md` (`Status: ready`, `ACCEPT:` present) and the agreed seams. Write down:

- the public signatures the checks call: names, arguments, return shapes, error cases
- the check files: test paths, lint/format/typecheck configs, fixtures, baselines
- the exact commands and their pass condition: `ACCEPT:`, the project's verify command, one command per seam

Confirm the seam list with the user. No test at an unconfirmed seam. Add anything missing to the spec before either role starts. The contract is the only input both roles share.

## 2. Brief the test author

Run the test author in a separate fresh session, test author first; subagents only for concurrent independent tasks, never for 1-1 tasks one after another. Use two separate fresh sessions for the two roles. Give it the spec path, the contract, the domain terms in `docs/CONTEXT.md`, and the repo's existing check commands.

Withhold the implementation: no diff, no implementer source, no summary from the implementer. If code already exists, author from the spec anyway; isolating the worktree is the runtime's job.

Deliverables:

- one check per seam, at the lowest layer that can fail for the right reason
- expected values from the spec, a worked example or a known literal, never recomputed the way the code computes them
- lint, format, typecheck and any static config or baseline the change needs; moving a threshold is a check change
- a red run: the command, its output, and why this failure is the right reason. A missing module is a valid first red; a passing check is not.

The test author writes no implementation. It may add declarations only when the contract fixes the signature and the check cannot load without one; those declarations throw, never return the expected value.

## 3. Freeze the checks

Record every check file with its hash (`git hash-object <file>`) in the spec log. Implementation starts only after that record exists.

Frozen means the implementer does not edit these files for the rest of the ticket. A post-freeze change is a new freeze: it names the clause it serves, the reason, and updates the hashes.

## 4. Brief the implementer

Run the implementer in the second separate fresh session (different agent, different family, not a sequential subagent). Give it the same spec and contract, the frozen check list with hashes, and the commands. Withhold nothing about the checks: it must read and run them.

Tell it:

- make the frozen checks pass; do not edit, skip, weaken or delete them
- no suppressions, no threshold or config changes, no `skip`/`only`/`todo`, no loosened types to get green
- a check that looks wrong goes back as a dispute citing the spec clause, not as an edit
- keep the diff inside the ticket; report `PASS`, `FAIL` or `BLOCKED` with the command and its output

## 5. Resolve disputes

The spec is the arbiter, not either agent. The test author cites the clause it encoded; the implementer cites the clause it breaks.

| finding | resolution |
| --- | --- |
| the check contradicts the spec | the test author fixes it, refreezes, records why |
| the code contradicts the spec | the implementer fixes the code |
| the spec is silent or ambiguous | stop and ask the user; write the answer into the spec first |

Never settle a dispute by editing the check to match the code.

## 6. Hand off

Run the verification step from a clean state. Prove ownership in the report: re-hash the frozen files and list any post-freeze change with its reason. Then review reads the diff; a check change inside the implementation window is a finding.

## Serial fallback

Use two separate fresh sessions with the same two briefs, test author first, and say "serial" in the report; subagents only for concurrent independent tasks, never for 1-1 tasks one after another. If only one model family is available, do not run this skill: build test-first and say the cross-family split was unavailable. A same-family split does not remove the shared blind spot. If one context must write both, do not run this skill. Say the split is unavailable and build test-first; a same-context pretend split is worse than no split because it looks independent.

## Output

```text
## Contract   spec path, seams, commands
## Frozen     files and hashes
## Families   test-author -> model (family); implementer -> model (family), or "one family, split not run"
## Author     agent, checks, red command and why it is the right red
## Build      agent, checks PASS/FAIL, counts
## Disputes   clause, resolution, refreeze
## Ownership  hash proof, post-freeze changes
```

## Hard rules

- Two roles, two agents, two contexts, two families. Never one agent or one family in both roles.
- The implementer writes no test or check, not even a throwaway; a missing check is a request to the test author.
- The test author never sees the implementation. The implementer never edits the checks.
- Expected values come from the spec, not from the code under test.
- Green by weakening a check is a failed build; report it instead.
- Every behavior worth testing gets the split. A comment or whitespace change with no behavior does not.
