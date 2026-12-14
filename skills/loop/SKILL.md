---
name: loop
description: Run one feature from vague request to verified done: grill, spec, user approval, plan, build test-first, review, verify. Use for non-trivial features or an unfinished spec.
---

# loop

You own one feature from a vague request to verified done. State lives in `docs/`, not in this chat. A fresh session must resume from the spec and log.

> Original to this repo. Built on ideas from mattpocock/skills, addyosmani/agent-skills, pstack, and Dex Horthy's anti-slop talk. See `NOTICE.md`.

## 0. Size the ceremony

Planning budget = probability the decision changes x cost to change it. A typo or a one-file change gets a test and a commit. A schema, public API, migration or cross-module feature gets a spec. Do not run a six-hour ceremony for a two-prompt change; do not guess at a schema.

Pick one execution budget from `models.md`: low, standard or high. It sets the review panel size, the effort and the reviewers per axis. Record `budget: <name>` in the spec log with the first task.

## 1. Clarify

If the request is vague, non-trivial or the user says "grill me", run the `grill-me` skill. It interviews in rounds, one recommended answer per question, until the design tree is empty. If it is not installed, run the same interview yourself: rounds of questions, one recommended answer each, until every branch is resolved.

Facts are your job: read the code, run the command, search the docs. Decisions are the user's: ask, do not guess. If the user is unreachable, decide only reversible things, mark each assumption in the spec, and stop before an irreversible action (schema, data deletion, external write, publish).

## 2. Spec

If `docs/specs/<slug>.md` already exists with `Status: ready`, skip to step 3. Otherwise write it. If `grill-me` ran, use the template it wrote; otherwise write the same sections. Required: one-sentence problem, observable outcome, non-goals, constraints, tasks, and one `ACCEPT:` command that exits 0 when the outcome is true. No acceptance check, no build.

Show the spec. Wait for explicit approval. Set `Status: ready` only then. Open questions must be empty.

## 3. Gate and plan

Read the spec's `Tracker:` line. With an issue URL, run `sh scripts/tracker.sh gate <n>` and stop on a non-zero exit with its refusal and `gh issue edit <n> --add-label spec:ready` remedy; never plan against an unapproved body. No `Tracker:` line, `tracker: none` or no `gh` means local mode: `Status: ready` is the gate.

Run `planning-and-task-breakdown`. It turns the spec into small tasks with acceptance criteria, dependencies and a build order. Each task must be verifiable on its own. Without it, split the spec yourself: small tasks, dependencies first, one acceptance check each. Update the spec's `## Tasks`; do not create a second task list.

## 4. Build

Work one task at a time. For each task, run `tdd` at the seam agreed in the spec/plan: red, minimal green, next slice. If it is not installed, keep the same discipline yourself: failing test first, then only enough code to pass it. Keep the diff inside the task.

Before the first line of code, name the exemplar. Read the context for the files you touch: the longest row in `docs/CONTEXT-MAP.md` when it exists, otherwise `docs/CONTEXT.md`. Then read `docs/EXEMPLARS.md` for the pattern the task changes and follow the golden file's structure, naming and seams. Log `Exemplar: <pattern> -> <file>` in `docs/specs/<slug>.log.md` first. With no row, ask one question before inventing a shape, then log `Exemplar: none, asked`.

When the task is non-trivial, run `split-build` around it: a different agent authors the tests and static checks from the spec before the implementation and freezes them. One agent never writes both the code and the checks it is judged by. If it is unavailable, write the checks from the spec yourself first, freeze them in the spec log, then write the code.

If tasks are independent and the runtime supports subagents, run `swarm` with one worker per ready task. Each brief is standalone: spec path, task, acceptance, seam, how to report. Workers report `PASS`, `ISSUES` or `BLOCKED` with evidence. Keep raw output in the worker; bring summaries and `file:line` into the main thread.

After each task, append a `## Cost <task>` block to `docs/specs/<slug>.log.md`: `budget`, `panel` (reviewer count), `tokens` and `wall`. Write `tokens: not measured` or `wall: not measured` when the runtime exposes no numbers. Never estimate either. No spec, no log.

If there are no subagents or no `swarm`, work serially in dependency order with the same standalone briefs. Do not fake parallelism.

## 5. Review

When every task is ticked, run `code-review` on the diff since the spec started. Fix the findings in one small pass. Do not rerank the two axes. If it is absent, read the diff yourself on both axes and report the findings. A human still reviews a stake-dependent subset; agent review is not sufficient.

## 6. Verify

Run `verify`. The spec's `ACCEPT` command comes first, then the project's own checks, then run the artifact and look. If it is absent, run the same ladder yourself. A green build is not evidence. For UI, capture 1440px and 390px. For a CLI or API, run it with a real input.

## 7. Done

Set `Status: done` only when `ACCEPT` exits 0 and `verify` passes. Append `docs/specs/<slug>.log.md` with the task, files, the `Exemplar:` line, each check and result, the unchanged `## Review panel` block from the review skills, the per-task `## Cost` blocks, and the next step. When the host provides a usage log (omp: `--mode json`), run `sh scripts/usage.sh <log>` and append `## Cost` with `tokens`, `wall` and `panel` from its one line. With no usable log, write `tokens: not measured` and `wall: not measured`; never estimate either. Write no log when there is no spec. For a tracked spec, post the same summary as a PR comment. A fresh checkout resumes with `sh scripts/tracker.sh resume <issue>`: issue, branch `spec/<slug>`, PR and the latest log. If the user wants a commit or PR, use `references/pr.md`; never commit, push or open a PR without approval.

## 8. After the merge

When the human says the PR is merged, ask one question before deleting anything: "Clean up now?" Offer to remove the worktrees and merged branches you created, to delete done specs with `sh scripts/prune-specs.sh --delete`, or to keep everything for inspection. Do not remove a worktree, branch, spec or log without a yes. Cleanup is destructive; a kept worktree is not a failure.

## Blocked

Ask the exact question a human must answer. Do not guess. If the user is away, record the question in the spec's `## Open questions` and stop at a reversible point.

## Output

```text
## Spec      path, Status
## Tasks     done/total
## Exemplar  pattern -> golden file, or "none, asked"
## Checks    command -> result
## Review    findings fixed, open
## Done      yes/no, or the one question blocking
## Cleanup   removed, kept, or not asked
```

Related: `bootstrap` (fallback: copy `templates/starter/` by hand and run its `verify.sh` before the first task)
