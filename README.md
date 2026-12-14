# ai-environment

**Grill a vague request into a spec. Approve it. One loop builds, tests, reviews and proves it.**

A portable operating kit for AI coding agents: 24 plain `SKILL.md` skills, a spec-first loop, `docs/` memory, a deterministic gate and a real benchmark. It works with omp, Claude Code or a plain Markdown skills directory. No network install, no runtime lock-in.

## The loop

```mermaid
flowchart LR
  A[grill-me] --> B[docs/specs/slug.md]
  B --> C{you approve?}
  C -->|no| A
  C -->|yes| D[planning-and-task-breakdown]
  D --> E[tdd / split-build / swarm]
  E --> F[code-review]
  F --> G[verify]
  G -->|ACCEPT fails| E
  G -->|ACCEPT passes| H[done]
```

1. **`grill-me`** interviews you in rounds, shows a plain four-line change brief, then writes `docs/specs/<slug>.md` with one `ACCEPT:` command.
2. **You approve the spec.** `Status: ready` is the gate.
3. **`planning-and-task-breakdown`** turns it into small, ordered, verifiable tasks.
4. **`loop`** builds one task at a time with `tdd`. `split-build` puts the tests in a different model family; `swarm` fans out independent slices.
5. **`code-review`** checks the diff on standards and spec; `interrogate` attacks it; `debate` attacks the decision.
6. **`verify`** runs the `ACCEPT` command, the project's checks, then the real artifact.
7. Done is `ACCEPT` exiting 0 plus a passing `verify`, not the agent saying so.

### What a run actually does

The seven steps above are the happy path. The loop also enforces:

- **Size the ceremony and pick a budget.** A typo gets a test and a commit; a schema gets a spec. `models.md` sets the review panel and effort (low/standard/high), recorded in the log.
- **Gate before code.** No build until `Status: ready` — or, for a tracked spec, the issue has `spec:ready` and `sh scripts/tracker.sh gate <n>` passes; a spec body changed after approval is refused.
- **Context and exemplar first.** Read `docs/CONTEXT.md`, or the longest `CONTEXT-MAP.md` row, then the `EXEMPLARS.md` pattern; log `Exemplar: <pattern> -> <file>` before the first line of code.
- **One task at a time.** `tdd` at the agreed seam. With `split-build`, the tests and static checks are frozen by a different agent before the code; `swarm` only for independent slices, serially otherwise.
- **A cost block per task.** Append `## Cost` (budget, panel, tokens, wall) to `docs/specs/<slug>.log.md`; write `not measured` when the host exposes no numbers, never an estimate.
- **Review the diff on two axes.** `code-review` for standards and spec; `interrogate` or `debate` when the change warrants; a human reviews the stake-dependent subset.
- **Verify in order.** The spec's `ACCEPT` first, then the project's checks, then the real artifact; UI at 1440 and 390, CLI or API with a real input.
- **Done and handoff.** `Status: done` only after `ACCEPT` exits 0 and `verify` passes; the log gets the files, checks, cost and review panel. A fresh session resumes from the spec and log. The PR body is the evidence; push and PR need your approval.
- **Cleanup is a question.** After the merge, the loop asks "Clean up now?" before removing worktrees, branches, done specs or logs.
- **Blocked means ask.** If a human must decide, it asks the one question and stops at a reversible point.

Small change? Skip the loop and name `tdd`, `code-review` or `verify` directly.

## Results (2026-12-14)

Real-model adherence, DeepSeek `deepseek-v4.1-flash`, n=11: **11/11**. The probe answered for every role.

Smoke benchmark, one run per arm (n=1). Both arms pass every acceptance check:

| Task | Acceptance | Environment | Vanilla | Reading |
| --- | --- | --- | --- | --- |
| 1, greenfield app | 14/14 | 1.95M tokens, 327.5 s, $0.0395 | 0.54M, 151.7 s, $0.0152 | the environment paid for its verification process |
| 2, existing app | 19/19 | 1.66M, 223.0 s, $0.0273 | 2.45M, 278.0 s, $0.0446 | the environment saved |

Task 1 is the honest loss: the environment agent read `skill://tdd` and `skill://verify`, wrote 23 files, ran a live check and used 32 turns and 54 tool calls; vanilla used 21 turns and 22 calls. Task 2 is the win: an existing app rewards reading before writing. n=1, wall includes machine contention; Claude is unmeasured (quota). Sources: `eval/results/2026-12-14/`, `benchmark/runs/`.

## Install

```bash
sh install.sh ~/.omp/agent/skills
sh install.sh --list
sh install.sh --uninstall ~/.omp/agent/skills
```

`--no-omp` skips the omp hooks and launchers, `--no-claude` skips the Claude Code guard, `--force` replaces an existing folder. Plain folders, no symlinks, no network. Five minutes from here: [`docs/QUICKSTART.md`](docs/QUICKSTART.md).

Portability: omp - skills and extras verified, role routing flags verified; Claude Code - extras install verified, skills and role routing unverified; any other host - plain Markdown, role routing unverified.

## Use it

Say **grill me about \<feature\>**, answer the rounds, approve the spec, say **build it**. `loop` plans, builds test-first, reviews and verifies. If the context is lost, point the next session at the spec and `docs/specs/<slug>.log.md`; that is the handoff.

Every skill runs when you name it:

`grill me about X` -> `grill-me` · `plan this spec` -> `planning-and-task-breakdown` · `build task 2 test-first` -> `tdd` · `review this branch` -> `code-review` · `try to break this diff` -> `interrogate` · `does this work?` -> `verify` · `why is this failing?` -> `diagnosing-bugs` · `clean this prose` -> `unslop` · `this keeps happening` -> `retro` · `which skill do I use?` -> `router`.

## Skills

24 skills: 17 adapted from four MIT-licensed packs, 7 original.

- **Spec and build:** `grill-me`, `planning-and-task-breakdown`, `tdd`, `split-build`, `swarm`, `bootstrap`, `prototype`, `domain-modeling`.
- **Review and prove:** `code-review`, `interrogate`, `debate`, `verify`, `diagnosing-bugs`, `retro`, `create-verification-skill`.
- **Learn and write:** `research`, `teach`, `socratic-tutor`, `unslop`, `writing-for-agents`, `principles`.
- **Run:** `loop`, `router`, `agent-lab`.

Adapted copies with local edits: `code-review`, `create-verification-skill`, `diagnosing-bugs`, `domain-modeling`, `grill-me`, `interrogate`, `planning-and-task-breakdown`, `research`, `retro`, `tdd`, `teach`, `writing-for-agents`. The other five adapted copies are unmodified; [`NOTICE.md`](NOTICE.md) lists every source and the change policy.

## What it writes

`docs/specs/<slug>.md` (the spec and task list), `<slug>.log.md` (what the loop did and left for next time), `CONTEXT.md`, `decisions.md`, `mistakes.md`, and an optional `feature-map.md`. Files appear when there is something to write. The spec and log are the handoff.

## The gate

```bash
sh verify.sh
```

Runs the skill budgets, install, model policy, change safety, review panel, retro, tracker, feature-map, eval, benchmark plan and both guard suites. The git pre-commit hook and CI run the same command. `eval/` holds the deterministic cases and the on-demand adherence suite; `benchmark/` holds the tasks, raw runs and checklist.

## Releases

A green `verify` on `main` cuts the next **patch** release automatically: it prepends a generated `CHANGELOG.md` entry, tags `vX.Y.(Z+1)` and publishes the release. Add `release:minor` or `release:major` to the PR before merge for a bigger or real release, or run `gh workflow run release.yml -f bump=minor|major`. Minor zeroes the patch; major zeroes both. The latest `vX.Y.Z` tag is the base; the changelog commit is `[skip ci]`, so it does not release itself.

## Compared

- **pstack** has a broader catalogue (architecture scans, triage, formal verification) and is runtime-specific.
- **`mattpocock/skills`** has the upstream spec-to-ticket pipeline but no `docs/` state, gate or benchmark kit.
- **This set** is the whole loop from request to verified done in one small, portable install. Breadth is smaller by design; the results above are the evidence, including the loss.

## Attribution

MIT; see [`LICENSE`](LICENSE). Each copied skill names its upstream repo, commit and changes; [`NOTICE.md`](NOTICE.md) lists every source and [`licenses/`](licenses/) holds the texts. What is still open: [`future.md`](future.md).
