---
name: principles
description: Apply pstack's engineering principles and Dex Horthy's anti-slop rules when designing, building, reviewing or writing. Use as a reference, not a session.
---

# principles

Short rules to apply while working. This is reference, not a procedure. Load it when a decision feels unclear or a diff feels too large.

> Adapted from [pstack](https://github.com/cursor/plugins/tree/67f6abcbeaa4b549c30f7fd7074424b3f747dcab/pstack), MIT, (c) Lauren Tan, and Dex Horthy, "12 Rules for a Software Factory That Doesn't Ship Slop", AI Engineer CODE 2026, https://www.youtube.com/watch?v=-NFMsM2y0Vk.

## Core

- **Laziness protocol:** bias toward deletion and the smallest change that solves the problem.
- **Foundational thinking:** get core types and data structures right before writing logic. Downstream code becomes obvious.
- **Redesign from first principles:** redesign as if the requirement had been a foundational assumption from day one, instead of bolting it on.
- **Attack the premise:** after two failed fixes that share a premise, write the premise down and test it directly.
- **Subtract before you add:** remove dead weight, redundant validators and stub references first.
- **Minimize reader load:** count layers between question and answer, and hidden state in the reader's head. Collapse one-caller wrappers; shrink mutable scope.
- **Outcome-oriented execution:** converge on the target architecture; do not preserve smooth intermediate states with throwaway compatibility code.
- **Experience first:** choose user delight over implementation convenience. Fewer polished features beat more rough ones.
- **Exhaust the design space:** build 2 to 3 competing prototypes and compare them before committing.
- **Build the lever:** for non-trivial work, build the tool that does it or proves it (codemod, script, generator, check) instead of working by hand.

## Architecture

- **Model the domain:** encode the domain in a structure instead of scattered conditionals.
- **Boundary discipline:** concentrate guards at system boundaries (CLI, config, network, external APIs). Trust internal types; keep business logic in pure functions.
- **Type-system discipline:** make illegal states unrepresentable, brand semantic primitives, parse external data at boundaries, exhaust variants.
- **Make operations idempotent:** converge to the same end state regardless of partial prior runs.
- **Migrate callers, then delete legacy APIs:** do it in the same wave instead of preserving compatibility layers.
- **Separate before serializing shared state:** eliminate the sharing first; serialize only when one shared writer is a real invariant.

For module shape and seams, see [references/codebase-design.md](references/codebase-design.md): deep modules, the deletion test, and the interface as the test surface.

## Verification

- **Prove it works:** verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, a self-report, or "it compiles".
- **Fix root causes:** trace each symptom to the first place the system went wrong and fix it there. A guard is a fix only when the state it handles is legitimate.
- **Sequence verifiable units:** break work into small units that each end in a verifiable state, check each before the next, and order delivery so the sequence proves itself.
- **Test behavior, not implementation:** assert what users can observe, so the test fails when behavior breaks and survives an internal refactor.
- **Explain the number:** before trusting a measurement, find what limits it and rule out that it measured something other than the work you think.

## Delegation

- **Guard the context window:** route bulk to subagents; keep summaries in the main thread, not raw payloads.
- **Never block on the human:** proceed and present the result, let them course-correct after the fact; reserve confirmation for irreversible actions.

## Meta

- **Encode lessons in structure:** encode a repeated rule as a lint, metadata flag, runtime check or script instead of more text.

## Anti-slop

From Dex Horthy's 12 rules:

- Outcomes over output; understanding over speed; your own thinking over the model's first draft.
- Plan before you build, but size the plan to expected pain: probability the decision changes x cost to change it. Do not debate a button colour; do get a schema right.
- Show plans and results visually when text is a wall.
- Let the agent observe what it built: browser, screenshot, video, `curl`, device run. A green unit test is not evidence that the artifact works.
- Recurring slop gets a deterministic gate (lint, test, check), not a prose reminder.
- Experiments can ship behind a feature flag; not every line needs production polish.
- Compound: turn repeated failures into evals and gates.
- Keep code, designs and decisions near the repo, not pasted through chat.
- A human still reviews a stake-dependent subset. Agent review and lint are useful, not sufficient.
- Slop is work that asks the reader to spend more effort understanding it than the producer spent making it.
