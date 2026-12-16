# In-place refactor and migration

Existing repos do not start agents on a messy codebase. Bring the baseline to a state agents can copy from, then keep it green while they work. These rules draw on the GitHub Copilot runtime rewrite (Stephen Toub, 2026-09-16): an 800,000-line runtime ported in place, component by component, on `main`, with existing end-to-end tests validating every step.

## Audit before rules lock

Audit the repo first: dead code, god files that need splitting, structure that keeps two conventions alive, lint and type rules currently off or failing, missing tests and missing verification commands. Write the audit as one file in `docs/` and have a human read it before rules or thresholds are locked. Then clean the baseline enough that the project, lint, types and tests run green on `main`. Agents must never be the first users of a messy repo: they copy what they see.

## In-place, not big bang

- **Atomic replacement:** port or rewrite one component at a time; replace the old implementation with a thin shim that calls the new one and delete the old code in the same change. `main` stays shippable at every commit.
- **No long-lived branch or dual maintenance:** rewriting in parallel on a side branch forces every concurrent change to be merged or rebuilt, and keeping old and new implementations behind a flag doubles dependencies and state. Both lose reviewability. Keep the old behavior only as the test oracle.
- **Every existing test runs against the new code at every step.** All end-to-end tests across the repo validate each slice. If a slice fails one, it does not land.
- **Small, self-contained slices:** one component per pull request, so the diff is reviewable by a human or an agent. Refactor a too-large component into ported-sized pieces before replacing it.
- **Waves, not components alone:** first move pure logic, then state ownership, then orchestration, then remove fallbacks and temporary shims, and finally simplify the new code once the scaffolding is gone.
- **Leaves inward:** pure helpers, content exclusion, shell utilities and file operations establish the pattern first. Stateful subsystems, tools, hooks, clients and protocol layers follow. The most coupled orchestration layer comes near the end, built upward from the leaves.

## Pilot before scale

Start with two small pull requests that establish the workspace, toolchain, lint rules, CI, build pipeline and coding instructions. Then take a few pure-logic primitives with no I/O or shared state and strong existing tests through the full process. These shipping pilots turn assumptions about layout, interop, packaging, testing and review into conventions the larger waves reuse. Only start the broad first wave after the machinery has run end to end.

## Protect the oracle

Refactoring is easy; making it correct is hard. A passing compile proves internal coherence, not that the contract was preserved. Treat existing behavior tests as independent ownership:

- Freeze end-to-end and contract tests before the refactor starts. The agent changing an implementation may not silently redefine correctness by weakening a test, updating a snapshot, raising a threshold, deleting an end-to-end test or applying a waiver label.
- Put the oracle behind separate ownership or approval when the host supports it.
- Layer checks with different failure modes so one mistake is not enough to ship a regression: oracle tests, static analysis, runtime evidence, review.
- A test change is a spec decision. If a test looks wrong, cite the spec clause, get approval, and record the refreeze and the reason.

## Translate first, redesign second

Preserve behavior and existing algorithms until the old implementation and temporary scaffolding are gone. Ownership, concurrency, performance and API redesign can then happen against a stable baseline. Redesigning during translation creates two variables moving at once and makes it impossible to tell which one caused a regression.

## Goals and guardrails from the rewrite

- **State the end state fully.** Vague goals produce partial migrations. Say what must be 100% moved, what must be deleted, and what may remain.
- **Static analysis is the inner loop.** Strict types and lint catch mechanical mistakes fast; keep them fast for parallel worktrees. An agent with a slow inner loop wastes more than one with an unclear instruction.
- **Stable context prefix.** Keep instructions, tool definitions and specs in stable, cacheable context. Append; do not rewrite the prefix between turns.
- **Keep mutation near the coordinator.** Exploration fans out; edits and integration stay near the main agent so strategy stays coherent and conflicts stay recoverable.
- **Explicit intent.** Name other active work, and say "do not touch" explicitly. Whatever capability is available may be used; name boundaries and out-of-scope in every brief.
- **Do not let peers merge each other.** Parallel workers over adjacent code need one coordinator or a human tiebreaker. A worker never reaches into another worktree; the orchestrator integrates.
- **One build/test lease.** Many concurrent agents each start a build or suite and stall one machine. Let the orchestrator grant one heavy-build lease at a time; workers defer builds and tests.
- **Rebase with the main agent,** not a subagent, and check every incoming change to a replaced component. Deleting old code in the same change as adding the replacement makes rebase conflicts surface changes you would otherwise miss.
- **No opportunistic optimization during a behavior-preserving refactor.** Capture perf wins after behavior is stable.

## Regression classes to test for explicitly

The rewrite's known regressions fell into a few recurring families. Aim the spec's risk section and oracle tests at them:

| Family | What to guard |
| --- | --- |
| Ambiguous semantics | implicit types, empty string versus missing, rounding, integer versus float serialization |
| Ambient behavior | locale, timezone, cwd, environment, auth, path and host-specific defaults captured at the right moment |
| Paired operations | state change plus emitted event or cancellation kept in sync |
| Blocking the host | synchronous work on a single-threaded loop; move heavy work off the main thread |
| Lifecycle | ownership, disposal, ordering, cancellation and handles outliving their objects |
| Overlooked features | callbacks, configuration, routing lost in migration; keep an end-to-end test per feature |
| Library differences | stricter replacements changing malformed-input behavior or error handling |
| Drift and rebase | concurrent main changes lost during rebase; check incoming changes to replaced code |
| Missing performance | lost memoization, duplicate copies, locks, polling, unbounded concurrency |

## Correction loop

Every observed agent mistake becomes a gate: architecture, type, lint, test, hook, then `AGENTS.md` or docs as the last resort. A `fix-agent-mistake` pull request must include the guardrail, not only the code fix. A waived or skipped test needs a reason, an owner and an expiry. A failure mode that appears twice becomes a standing instruction, a reusable skill, an eval or a harness rule.
