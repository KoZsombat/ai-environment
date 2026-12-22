---
name: swarm
description: Fan out parallel workers on independent slices or races, drain them, and return one report. Use for parallel coverage, exploration, or verifying many packages.
---

# swarm

Fan out N workers, drain them, return one report. Use it when the work partitions cleanly or you want N attempts at the same question.

> Adapted from [pstack](https://github.com/cursor/plugins/tree/67f6abcbeaa4b549c30f7fd7074424b3f747dcab/pstack/skills/swarm), MIT, (c) Lauren Tan. Changes: no model routing or runtime-specific subagent fields, serial fallback.

## Start

Open a todo list with one entry per phase before launching anything: frame, fan out, aggregate, report.

Use `swarm` only for concurrent independent slices (tasks, races or exploration): subagents only for concurrent slices, never for 1-1 tasks one after another. For 2+ independent ready tasks, dispatch one worker per ready task concurrently in one message.

## Phase A: Frame

1. State the done predicate and the artifact or report the swarm must return.
2. Choose the shape: partition into slices, race N workers on identical briefs, or mix both. For a race or mix, declare `first pass`, `rank all`, or `best-of` before spawning.
3. Give each worker its own writable output when it writes. When workers verify or measure commits, the brief names the exact SHAs. A measurement brief also names the method: sample count, what one sample is, and the order. The main thread is the orchestrator: it validates owned paths and interfaces for overlap before dispatch, integrates results, and grants one heavy build/test lease at a time; workers do not run full builds or suites without that lease.
4. Decide the evidence each worker must return. No evidence means no result.

## Phase B: Fan out

Spawn all N workers in one message when the runtime supports subagents. Run them in the background where possible. If the runtime has no subagents, run the same briefs one at a time and say that it was serial.

Every brief stands alone. Include:

- the goal and scope
- the exact slice or race arm, owned paths and explicit out-of-scope
- how to verify, including which cheap checks are allowed without a build lease
- what to report, in `PASS`, `ISSUES` or `BLOCKED` form, with evidence

A worker that can prove a defect reports `ISSUES` and lists every issue it can prove, not only the first. If a worker drops out, proceed with N-1 and note the gap.

## Phase C: Aggregate

Read the terminal results. Drop a result that does not record the evidence its brief named, and respawn that worker once. After a second miss, record a gap. A gap is not a pass.

For coverage, every required slice needs a result. For a race, apply the selection rule declared up front. Do not paste raw worker dumps into the report.

## Phase D: Report

```text
## Shape      slices | race | mixed; selection rule
## Results    worker -> PASS | ISSUES | BLOCKED, one line of evidence
## Issues     file:line, one line each
## Gaps       dropped workers, missing evidence
## Verdict    pass | issues | blocked
```

## Rules

- The main thread is the orchestrator for one worker or many, and integrates every result.
- A worker never widens scope, edits another worker's worktree or merges; it reports the issue instead.
- At most one heavy build or test lease runs at a time on a shared machine.
- Do not spawn a worker without a standalone brief.
- Do not count a gap as a pass.
- Keep raw output in the worker; bring summaries and `file:line` to the main thread.
- A race without a declared selection rule is not a race.
