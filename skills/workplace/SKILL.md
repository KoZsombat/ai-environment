---
name: workplace
description: Turn a repo or idea into a trustworthy AI workplace with owned-path issues, guardrails and proof. Use when setting up, hardening or handing off a repo for agents.
---

# workplace

The human signs; the agent prepares and proves. Build a repo where any agent can take a small issue, work in isolation, prove its own result and land it without a human reading every diff. State lives in `docs/` and git, never in chat.

> Original to this repo. Integrates the day-zero workplace, in-place refactor and multi-feature orchestration ideas; see `NOTICE.md`.

Related: `bootstrap` (fallback: copy `templates/starter/` with `sh templates/init.sh <dir> "<name>"` and run its `verify.sh`), `grill-me` (fallback: ask one question per round with a recommended answer until the design tree is empty), `planning-and-task-breakdown` (fallback: write `docs/specs/<slug>.plan.md` and the tasks yourself), `loop` (fallback: drive tasks one at a time test-first and verify each), `research` (fallback: gather primary sources with URL and read date), `retro` (fallback: turn a repeated mistake into the strongest gate and its replay proof)

## 1. Print the stage and pick the mode

Read the current project from disk, even when the directory is empty or has no commits: `git status`, manifests, `AGENTS.md`, `docs/`, `.github/`, `verify.sh`, `scripts/` and `tests/`. Compute the stage from files on disk, not chat:

| Stage | State on disk | Next step |
| --- | --- | --- |
| 0 idea | no `docs/research/<slug>.md` and no spec | idea |
| 1 interview | no `docs/specs/<slug>.md` | interview |
| 2 spec | `Status: draft` | approve the spec |
| 3 plan | no `docs/specs/<slug>.plan.md` | plan |
| 4 distribute | plan ready, no issues | distribute |
| 5 environment | audit, `verify.sh`, CI or hooks missing | build the workplace |
| 6 rules | guardrails or project skills missing | lock rules and skills |
| done | every task done and proof green | hand off |

Print the stage, the mode and the evidence that chose it. Mode: **create** for an empty directory or new repo, **refactor** for an existing repo, **operate** when `doctor` and base checks pass on a fresh clone. Then write or refresh `docs/workplace-plan.md` in the exact format of [references/plan.md](references/plan.md): `## Mode`, `## Audit`, `## Steps`, `## Start the loop`.

Do not create app files, issues, hooks, rules or any other workplace file before the human approves the plan. After writing the plan, stop and show the ready-to-paste prompt from `## Start the loop`: "Grill me about docs/workplace-plan.md. Read that file first and turn it into a spec." Details: [references/pipeline.md](references/pipeline.md).

## 2. Idea (only when there is no idea, or for a hackathon)

Skip without asking when a clear spec exists. Ask product mode ("what already works") or event mode ("what wins here"). Product: find 5+ similar products with sources and date, then a gap table. Event: capture deadline, tracks, rubric, sponsor prizes, past winners and public judge info; a blocked page asks for pasted text instead of guessing. Copy nothing: past winners are inputs, never templates. Every claim stores its source URL and read date; unverified claims and judge preferences are labeled as inference. Write three or more ideas per gap or track, each scored `fit x wow x buildability` with the evidence, riskiest assumption, cheap test, fallback and 30-second hook. The human's pick is recorded in `docs/decisions.md` under their name. Output: `docs/research/<slug>.md`.

## 3. Interview and spec

Ask the design tree in rounds: options and one recommended answer per question. Facts are yours; decisions are the human's. Record every answer in `docs/decisions.md` under the human's name; an agent name fails validation and unanswered decisions block the plan. Pin terms in `docs/CONTEXT.md`. Attack the draft for contradictions, then write `docs/specs/<slug>.md` as `Status: draft`: goal, users, behavior, data, interfaces, non-goals, acceptance, and a **Risks** section that selects verification layers. A cold read by a fresh context must restate the product from the file alone. Show the spec; set `Status: ready` only after the human approves it, with `## Open questions` empty.

## 4. Plan

Write `docs/specs/<slug>.plan.md` before tasks: types and signatures, module edges, data flow, failure modes, rollback. Tasks fit one agent session; each names exact owned paths and interfaces so same-wave work cannot collide, a `verify:` list with command and evidence per layer, `Depends on:` edges, and a root-cause group. Label migrations, auth, payments and data deletion `one-way`. Overlapping owned paths in one wave is a planning error: name the conflict and stop. The human approves before distribution.

## 5. Distribute

One issue per task, self-contained: goal, owned paths, interfaces, acceptance command, `verify:` list, dependencies, linked decisions. Labels: wave, status, `one-way`; dependencies as blocked-by links. Re-running updates in place and never duplicates. Local fallback: `docs/specs/` is the tracker. Starting an issue creates the `spec/<slug>` branch and worktree and prints the brief.

## 6. Build the workplace

Only after the plan is approved and the loop is started. A high-trust repo makes the wrong thing hard and proves the right thing worked. Do not open issues until a fresh clone passes `doctor`, base checks and `main` is green. **Create** starts from the starter plus a few real exemplar files that pass lint, types and tests. **Refactor** audits the repo first; a human reads the audit before rules are locked, then the baseline is made clean and green under frozen oracle tests. Details: [references/environment.md](references/environment.md) and [references/refactor.md](references/refactor.md).

## 7. Lock rules, skills and gates

Ship only what earns its upkeep: at most 8 project skills, 3 hooks, 1 CI workflow, 1 verify command and 3 MCP servers. Hooks: pre-commit secret scan plus verify, owned-path check on the pull request, destructive-command guard. CI runs lint, types, tests, acceptance, mutation on changed code and runtime verification; it is the merge gate. A pull request touching paths outside its issue fails; a `fix-agent-mistake` pull request fails unless it adds or updates a guardrail; `one-way` issues need human approval before merge. `AGENTS.md` names layout, commands, how to take an issue, how to verify, when to stop and ask, and which signals to emit. Write one way per thing; delete the old way.

## 8. Orchestrate single and multiple features

The main thread is the orchestrator for a single feature and for a program of ready features: even one spec runs through the same path. Record the program in `docs/program.md`; check it with `sh scripts/program-check.sh`; dispatch only waves whose owned paths and interfaces do not overlap. Use read-only subagents for exploration and review; give each writer its own branch and worktree when the host supports it. Every brief carries the spec, owned paths, interfaces, explicit out-of-scope, acceptance and report format. The parent integrates and merges; a worker never annexes a sibling's worktree or widens scope. Allow one heavy build or test lease at a time on the machine. Details: [references/orchestration.md](references/orchestration.md).

## Before finish

- The mode, audit and stage are printed; `docs/workplace-plan.md` is written before any other change and the human signed every decision and the spec.
- Owned paths do not overlap in a wave; no issue opened before the baseline gate.
- The generated repo has the guardrails, one verify command, one CI workflow and no more than the budget.
- Every repeated mistake has a deterministic gate, not a new prose rule.
- `docs/program.md` is current; workers stayed inside owned paths; the parent integrated.
- The handoff names the issues and the one next command.

## Output

```text
## Stage    current -> next
## Mode     create | refactor | operate
## Audit    findings, or "not needed"
## Spec     path, Status
## Plan     tasks, owned-path conflicts, one-way items
## Gate     fresh clone + verify exit code
## Issues   URLs or local identifiers, idempotent
## Program  feature count, waves, worker status
## Next     one command or question
```
