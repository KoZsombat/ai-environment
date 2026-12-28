---
name: loop
description: Run ready features from request to verified done through one orchestrator: restate, grill, spec, plan, build, review, verify, PR. Use for non-trivial features.
---

# loop

You own one or more features from a vague request to verified done. Workflow state lives in `docs/`, not in this chat: spec, log and scratch stay local-only during the loop and the PR is the resume after cleanup. A fresh session resumes from the spec and log while they exist. The main thread is the orchestrator whether one spec or a program of ready specs runs in this session.

> Original to this repo. Built on ideas from mattpocock/skills, addyosmani/agent-skills, pstack, and Dex Horthy's anti-slop talk. See `NOTICE.md`.

## 0. Size the ceremony

Planning budget = probability the decision changes x cost to change it. A typo or a one-file change gets a test and a commit. A schema, public API, migration or cross-module feature gets a spec. Do not run a six-hour ceremony for a two-prompt change; do not guess at a schema.

Pick one execution budget from `models.md` (beside this skill in a target repo; at the root in this repo): low, standard or high. Default `low` for a single-file/typo task, `standard` for multi-file, `high` for one-way; record `budget: <name>` in the spec log with the first task.

Several ready specs in one session: record them in `docs/program.md` and run `sh scripts/program-check.sh` before dispatch; a single feature is a one-row program and uses the same path. Read [references/program.md](references/program.md).

## 1. Restate and clarify

Before any spec file, run `in-your-own-words`: one short paragraph naming who it is for, what changes, what stays the same, and what done looks like. Show it and wait for a yes. No spec file, no code and no file edits before that yes. If the skill is not installed, show the same paragraph yourself.

If the request is vague, non-trivial or the user says "grill me", run the `grill-me` skill; if it is not installed, run the same interview yourself until every branch is resolved.

Facts are your job: read the code, run the command, search the docs. Decisions are the user's: ask, do not guess. If the user is unreachable, decide only reversible things, mark each assumption in the spec, and stop before an irreversible action (schema, data deletion, external write, publish).

## 2. Spec

If `docs/specs/<slug>.md` already exists with `Status: ready`, skip to step 3. Otherwise write it. The `## Problem` starts with the restatement you confirmed. If `grill-me` ran, use the template it wrote; otherwise write the same sections. Required: one-sentence problem, observable outcome, non-goals, constraints, tasks, and one `ACCEPT:` command that exits 0 when the outcome is true. No acceptance check, no build.

When the draft exists and the change is non-trivial or multi-file, run `council` in `pre-spec` mode on the draft before approval; skip a single-file or typo change. Seat 3-5 distinct critics with at least one dissenter, label the panel simulated, and turn evidence-backed concerns into missing requirements, risks, non-goals and open questions you fix in the draft. The council does not write, approve or gate the spec; the user still approves it in this step. If `council` is not installed, run the same simulated panel and synthesis yourself.

Immediately before showing the spec for approval, run `in-your-own-words` (fallback: write the summary yourself) and show its short summary: at most eight lines covering who it is for, what changes, what stays the same and what done looks like. Then show the spec path and its one `ACCEPT:` command, then the full spec. The summary never replaces the spec. Wait for explicit approval. Set `Status: ready` only then. Open questions must be empty; a seed spec may carry `## Deferred` entries tied to tasks.

## 3. Gate and plan

Read the spec's `Tracker:` line. Local mode (`tracker: none`, no URL or no `gh`): `Status: ready` is the gate. Tracked mode: the issue body is the spec. A maintainer adds `spec:ready`; `sh scripts/tracker.sh seal <n>` posts exactly one `spec-hash` comment; `sh scripts/tracker.sh gate <n>` passes only when the label was applied by a maintainer, the hash comment is present and singular, and the body hash still matches. Stop on a non-zero gate with its refusal and remedy; never plan against an unapproved body.

Run `planning-and-task-breakdown`. It turns the spec into small tasks with acceptance criteria, dependencies and a build order. Each task must be verifiable on its own. Without it, split the spec yourself: small tasks, dependencies first, one acceptance check each. Update the spec's `## Tasks`; do not create a second task list.

## 3.5 Branch and commits

Before code, create the `spec/<slug>` branch or worktree; the tracker resume assumes that name and the base stays clean. Record cleanup consent in the spec once, from the first grill: `Cleanup: preauthorized (worktrees/branches, spec/log, evidence, scratch)`; if a ready spec has none, ask before cleanup. Keep spec, log and scratch as local-only untracked workflow docs and never commit them; run the task's checks before committing; commit one task at a time with code/tests, plus `docs/evidence/<slug>/` only as the PR-proof exception. Keep the diff inside the task.

## 4. Build

Work one task at a time within a feature; 2+ independent ready tasks in a wave run concurrently through `swarm` below. Before a task marked `Re-grill` (or the next task named in a resumed `## Resume`), run one bounded task-scoped `grill-me` round for its deferred decisions, update the same spec's `## Decided`/`## Tasks` and log, then write code. If the answer changes scope or `ACCEPT`, stop for spec approval. For each task, run `tdd` at the seam agreed in the spec/plan (fallback: failing test first, then only enough code to pass it). Keep the diff inside the task.

Before the first line of code, name the exemplar. Read the context for the files you touch: the longest row in `docs/CONTEXT-MAP.md` when it exists, otherwise `docs/CONTEXT.md`. Then read only the `docs/EXEMPLARS.md` row for the pattern the task changes and the skill reference sections the task needs on demand; follow the golden file's structure, naming and seams. Log `Exemplar: <pattern> -> <file>` in `docs/specs/<slug>.log.md` first. With no row, ask one question before inventing a shape, then log `Exemplar: none, asked`.

Resolve the role table from `models.md` (the copy beside this skill in a target repo, or the root copy here; never improvise from the host catalog) before building. Print each resolution as `<role> -> <model> (<family>)` plus the chosen budget. A single task builds test-first with `tdd` in the main thread: subagents only for concurrent independent tasks, never for 1-1 tasks one after another. If the user invokes `split-build` for one task, use two separate fresh sessions serially, never sequential subagents; if the host has no second family, state the reason and fall back to serial `tdd` in the main thread; never fake a same-family split. A disputed check goes to the spec clause, not an edit.

Use `swarm` for independent tasks: with 2+ independent ready tasks, `swarm` is mandatory when the host supports subagents; dispatch them concurrently, one worker per ready task, never one after another. Each brief is standalone: spec path, task, acceptance, seam, how to report. Workers report `PASS`, `ISSUES` or `BLOCKED` with evidence. Keep raw output in the worker; bring summaries and `file:line` into the main thread.

In a multi-task wave, every ready task goes to a worker; the main thread does not take one of the wave's tasks alongside the workers.

After each task, append to `docs/specs/<slug>.log.md`: a `## Cost <task>` block with `budget`, `panel` (reviewer count), `tokens` and `wall`; one `## Decisions` row per decision as `decision | evidence | reversible?`, where evidence is the file, command or `ACCEPT` output that settles it and reversible means the next session can undo it alone; and a refreshed `## Resume` block holding the branch, the last green check with its exact command, the next task and any open question. A fresh session resumes from `## Resume` alone and reruns its check first. Write `tokens: not measured` or `wall: not measured` when the runtime exposes no numbers. Never estimate either. No spec, no log.

Keep the main context lean: refresh the host's context note after each result with a few-line `small note` (asked, changed, check) at each task boundary in the same turn as the log's `## Resume`; keep raw output in the worker, and read a skill reference on demand instead of loading every reference into the main thread.

The main thread is the orchestrator even for one feature. It validates owned paths and interfaces before dispatch, composes standalone briefs with explicit out-of-scope, dispatches read-only subagents for exploration and review, runs blind test/code authorship, and gives each mutating slice its own branch and worktree when the host supports worktrees. Grant one heavy build/test lease at a time; workers defer full builds and suites. The parent integrates, resolves conflicts and re-runs the checks; a worker never edits another worktree, widens scope or merges. Update `docs/program.md` and each feature log as waves close, and review the combined diff.

If there are no subagents or no `swarm`, work serially in dependency order with the same standalone briefs and print the missing facility or family reason. Do not fake parallelism.

## 5. Review

When every task is ticked, run `code-review` on the diff since the spec started; the panel and disclosure come from `models.md`, `code-review` and `dispatch.md`. Fix the findings in one batch: batch the edits, run the focused check, then run `ACCEPT:` once. A human reviews auth, data, API, UI, cost or consumer changes. Run `interrogate` or `debate` when the change warrants; they are not automatic loop steps.

## 6. Verify

Run `verify`. The spec's `ACCEPT` command comes first, then the project's own checks, then run the artifact and look. If it is absent, run the same ladder yourself. A green build is not evidence. Runtime proof goes through the surface contract: never assume a browser or one surface; a missing adapter reports `no driver`. For UI, capture 1440px and 390px. For a CLI or API, run it with a real input. If `ACCEPT` fails, return to step 4 with the failure. Review findings get one fix pass as a batch, with one `ACCEPT:` run at its end; a frozen-check dispute goes to the spec. If the fix needs a human decision, stop at Blocked.

## 7. Council (post-implementation)

After `verify` passes and before the proof report, when the change is non-trivial or multi-file, run `council` in `post-implementation` mode on the built artifact, not just the diff; skip a single-file or typo change unless the user asks. Seat 3-5 distinct critics with at least one dissenter, label the panel simulated, and ground every take in observable artifact evidence with claim tags and falsifiers. Show the disagreement map and challenge round, debate the user's challenges with the same evidence bar, and end with the chair synthesis and next steps. The council cannot override review or verification, approve a one-way change or edit code; record its findings and any unresolved disagreement in the log. If `council` is not installed, run the same simulated panel, evidence bar, disagreement map and debate yourself. Only after the council show the proof report and wait for the user's yes.

## 8. Done and PR

Set `Status: done` only when `ACCEPT` exits 0 and `verify` passes. Append `docs/specs/<slug>.log.md` with the task, files, the `Exemplar:` line, each check and result, the unchanged `## Review panel` block from the review skills, the per-task `## Cost` blocks, the `## Decisions` trail, the final `## Resume` block (branch, last green check with its command, next task, open question), and the next step. A fresh session resumes from that `## Resume` block while the local log exists. When the host provides a usage log (omp: `--mode json`), run `sh scripts/usage.sh <log>` and append `## Cost` with `tokens`, `wall` and `panel` from its one line. For an interactive omp session, sum its transcript and child-agent logs from `~/.omp/agent/sessions/<project>/`: `{ cat <session>.jsonl; cat <session-dir>/*.jsonl; } | sh scripts/usage.sh -`; the reviewer count is the `panel` size. With no usable log, write `tokens: not measured` and `wall: not measured`; never estimate either. Write no log when there is no spec.

Show the full proof report (`## Evidence`) and wait for explicit `good` before creating the PR; the report carries every task's full evidence inline — command, exit code, raw output lines and artifact path — not only in commits or artifact links. On yes:
1. Compose the PR body from `references/pr.md` while the spec and log still exist: What, Why with `Issue: #<n>`, Could break, the exact `ACCEPT` and its exit code, the Evidence table under `docs/evidence/<slug>/` (2 MB per file, raw URL), and the cleanup consent line from the spec.
2. Delete the local spec, log and scratch for a self-contained PR body.
3. Do that deletion before the final commit and push; keep `docs/evidence/<slug>/` committed as the PR-proof exception so raw URLs work. If the PR body still needs spec content, keep the local spec until after PR creation, then delete it.
Push the branch and open the PR with `gh pr create --body-file <temp>`: the normal profile asks, an auto/yolo profile allows the task-safe branch push and PR creation. Stop at opening the PR unless the user asked for post-PR work: then hand off to `ship` (default `ready`; merge only when explicitly asked). For a tracked spec, post the same summary as a PR comment using the attribution and secret-preview rules in `contribute`. Without a tracker, resume from the PR body after cleanup.

## 9. After the merge

When the human says the PR is merged, run the cleanup authorized by the spec or PR body's recorded `Cleanup: preauthorized` consent: remove the worktrees and merged branches you created, delete `docs/evidence/<slug>/`, done spec/log and scratch, and commit the tracked deletions in a post-merge cleanup commit on a cleanup branch (never push `main`/`master`; ask before any push or PR). If no consent is recorded, ask one question with the four item names before deleting anything. Do not remove a worktree, branch, spec, log or evidence file without a yes. Cleanup is destructive; a kept worktree is not a failure. The human merges; a green `main` runs the release workflow. The loop does not merge, tag or release.

## Blocked

Ask the exact question a human must answer. Do not guess. If the user is away, record the question in the spec's `## Open questions` and stop at a reversible point.

## Output

```text
## Spec      path, Status
## Tasks     done/total
## Exemplar  pattern -> golden file, or "none, asked"
## Evidence
ACCEPT  <command> -> exit <code>
<key raw output lines, unchanged>
verify  <command> -> <result> -> <artifact path>
## Review    review panel: <n> reviewers, <m> family/families; each reviewer model, family, tokens, wall; findings fixed, open
## Council   <pre-spec|post-implementation>: seated critics and dissenter, top disagreement, next steps, unresolved
## Done      yes/no, or the one question blocking
## Cleanup   removed, kept, or not asked
```

Related: `in-your-own-words` (fallback: write the restatement yourself), `bootstrap` (fallback: copy `templates/starter/` by hand and run its `verify.sh` before the first task), `ponytail` (fallback: keep to the smallest complete change yourself)
