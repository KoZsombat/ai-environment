---
name: workplace
description: Plan a trustworthy AI workplace: read the repo, classify create, refactor or operate, write docs/workplace-plan.md and hand off to the loop. Use for setup or hardening.
---

# workplace

The human signs; the agent prepares and proves. This skill reads a project, writes one workplace plan and hands off; actual creation, refactor and orchestration run in the normal loop after approval. State lives in `docs/` and git, never in chat.

> Original to this repo. Integrates the day-zero workplace, in-place refactor and multi-feature orchestration ideas; see `NOTICE.md`.

Related: `bootstrap` (fallback: copy `templates/starter/` with `sh templates/init.sh <dir> "<name>"` and run its `verify.sh`), `grill-me` (fallback: ask one question per round with a recommended answer until the design tree is empty), `planning-and-task-breakdown` (fallback: write `docs/specs/<slug>.plan.md` and the tasks yourself), `loop` (fallback: drive tasks one at a time test-first and verify each), `research` (fallback: gather primary sources with URL and read date), `retro` (fallback: turn a repeated mistake into the strongest gate and its replay proof)

## 1. Read the current project

Read the current project from disk, even when the directory is empty or has no commits: `git status`, manifests and tool config, `AGENTS.md`, `README.md`, `docs/`, `.github/`, `verify.sh`, `scripts/` and `tests/`, including any preview script or CI preview job. Compute the mode from files on disk, not chat, and print the mode with the evidence that chose it:

| Mode | Evidence |
| --- | --- |
| create | empty directory, no commits, or only a stub with no app or tests |
| refactor | existing app or tests, and `doctor`, base checks or `verify.sh` missing, red or not green on a fresh clone |
| operate | already high-trust: audit done, `verify.sh` and base checks pass on a fresh clone, `main` green |

When evidence is mixed, pick the earlier mode and say why.

## 2. Write the plan

Write or refresh only `docs/workplace-plan.md`, in the exact format of [references/plan.md](references/plan.md), with concrete create, refactor and operate tracks: `## Mode`, `## Audit`, `## Preview`, `## Steps`, `## Start the loop`. The Preview contract names the preview command or URL, the CI preview job and the evidence path `docs/evidence/<slug>/`, or `none` with the reason when the project has no preview; keep it host-neutral.

No app, issue, hook, rule, worktree or other workplace file is created or edited before the human approves the plan. `docs/workplace-plan.md` is the only file this skill writes.

## 3. Stop and hand off

After writing the plan, stop. Show the plan path, the mode and the ready-to-paste prompt from `## Start the loop`:

```text
Grill me about docs/workplace-plan.md. Read that file first and turn it into a spec.
```

The plan's `## Steps` carries the concrete create and refactor steps; do not execute them here. After approval the human pastes the prompt; the normal loop turns the plan into a spec and executes it. A create plan hands off to a ground-up seed spec with per-task re-grill; 0-to-prod scaffolding stays out of scope.
