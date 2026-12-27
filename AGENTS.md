# ai-environment

A portable operating kit for AI coding agents: plain Markdown skills, `docs/` state, deterministic gates, a benchmark and a high-trust workplace path. Works with omp, Claude Code or any Markdown skills host.

## What I want

Feature addition from request to verified done is the primary path, with no human line-by-line diff review or a small sample. Trust comes from architecture, deterministic checks, runtime verification and a landing loop; reference thousands of agent PRs a month with roughly 0.5% reverted. `workplace` only plans and never displaces the loop; the create/scaffold track and 0-to-prod benchmark are not pursued. Humans sign product decisions and `one-way` changes; current gaps are in `TODO.md`.

## Rules

- Workflow state lives in `docs/`, never in chat: an active loop's spec, log and scratch stay local and untracked; commits hold code, tests and the `docs/evidence/<slug>/` PR-proof exception; after explicit good compose the PR body from the spec, delete the local spec and push; the PR is the resume.
- Done is the `ACCEPT:` command exiting 0 plus `sh verify.sh`.
- Loop cleanup needs recorded first-grill consent; after merge, remove worktrees, merged branches, `docs/evidence/<slug>/` and remaining spec/log in a post-merge cleanup commit, never pushing `main`/`master`.
- Work in a git worktree and branch per task; commit under the user's configured identity (`KoZsombat <csumpicsumi@gmail.com>`). Never create or configure a fake git user.
- Skills: one job each; description 35 words or fewer; body 150 lines or fewer; a source line after the frontmatter; no skill named outside its `Related:` line with a fallback; every reference linked; README index and NOTICE updated. No skill count cap, but every skill needs a distinct job and a test.
- Keep the kit portable: no stack-specific skill rules, no runtime lock-in, no network in tests or install.
- A single skill must not do everything; compose focused skills, scripts and templates.

## Layout

```text
skills/         41 skills, one SKILL.md per folder plus linked references
rules/          global.md (installed working rules) and repo-AGENTS.md (consumer template)
docs/           project memory: specs, context, decisions, mistakes, constraints, security, tracker
templates/      starter repo and init.sh
scripts/        tracker, usage, release, models-check, prune-specs
hooks/          pre-commit gate for this repo
extras/         omp profiles, launchers and the shared safety guard
tests/          shell test suites run by verify.sh
eval/           deterministic cases and adherence suite
benchmark/      tasks, raw runs and publication checklist
TODO.md         current gaps and open work
```

## Commands

```text
sh verify.sh              # the one gate: skills, install, models, safety, tracker, eval, benchmark plan, hooks
sh tests/skills-test.sh   # skill budget/index check
sh install.sh --list      # skills and hooks installed from a target directory
sh install.sh ~/.omp/agent/skills
```
