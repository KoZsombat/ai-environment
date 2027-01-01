<div align="center">

<img src="docs/assets/logo.svg" alt="ai-environment split kite mark logo" width="72" height="72">

# ai-environment

**Grill a vague request into a spec. Approve it. One loop builds, tests, reviews and proves it.**

A portable operating kit for AI coding agents: 41 plain `SKILL.md` skills, a spec-first loop, `docs/` memory, a deterministic gate and a real benchmark. It works with omp or a plain Markdown skills directory. No network install, no runtime lock-in.

**[Landing page](https://kozsombat.github.io/ai-environment/) · [Quickstart](docs/QUICKSTART.md) · [GitHub](https://github.com/KoZsombat/ai-environment) · [Exemplars](docs/EXEMPLARS.md) · [Roadmap](TODO.md)**

![skills](https://img.shields.io/badge/skills-41-3fb950?style=flat-square)
![skill files](https://img.shields.io/badge/skill%20files-419-3fb950?style=flat-square)
![runtime](https://img.shields.io/badge/runtime-any%20agent%20CLI-3fb950?style=flat-square)
![verified](https://img.shields.io/badge/verified-sh%20verify.sh-1f6feb?style=flat-square)

</div>

## What's in this repo

| Path | Role |
| --- | --- |
| `install.sh`, `skills/`, `rules/`, `extras/`, `models.md`, `licenses/`, `NOTICE.md` | Download and install: `install.sh` copies these into your host |
| `templates/`, `docs/QUICKSTART.md` | Starter repository and five-minute walkthrough |
| `docs/`, `scripts/`, `hooks/`, `verify.sh`, `AGENTS.md`, `TODO.md` | Project memory, repository checks and helpers |
| `dev/` | Maintainer-only tooling: `tests/`, `eval/`, `benchmark/`, `website/`, `prototype/` |

## The loop

```mermaid
flowchart LR
  A[in-your-own-words] --> B[grill-me]
  B --> C[docs/specs/slug.md]
  C --> D[council pre-spec]
  D --> E{you approve?}
  E -->|no| B
  E -->|yes| F[planning-and-task-breakdown]
  F --> G[tdd / split-build / swarm]
  G --> H[code-review]
  H --> I[verify]
  I -->|ACCEPT fails| G
  I -->|ACCEPT passes| J[council post]
  J --> K[done + PR]
```

1. **`in-your-own-words`** restates the goal in plain language and waits for a yes. Then **`grill-me`** interviews you in rounds, shows a plain four-line change brief, then writes a draft `docs/specs/<slug>.md` with one `ACCEPT:` command. For a non-trivial or multi-file change, **`council`** in `pre-spec` mode critiques the draft from 3-5 perspectives before you approve; a single-file or typo change skips it.
2. **You approve the spec.** `Status: ready` is the gate; a tracked issue also needs `spec:ready` and a sealed body hash.
3. **`planning-and-task-breakdown`** turns it into small, ordered, verifiable tasks.
4. **`loop`** builds one task at a time with `tdd`. `split-build` puts the tests in a different model family; `swarm` fans out independent slices.
5. **`code-review`** checks the diff on standards and spec; run `interrogate` or `debate` when the change warrants. A human reviews the stake-dependent subset.
6. **`verify`** runs the `ACCEPT` command, the project's checks, then the real artifact.
7. **`council`** in post-implementation mode (non-trivial or multi-file changes) seats 3-5 simulated critics with conflicting lenses and at least one dissenter, grounds every take in artifact evidence, maps disagreement and debates your challenges before the chair synthesis and next steps.
8. Done is `ACCEPT` exiting 0 plus a passing `verify`, not the agent saying so. The PR body is the proof; the loop stops at opening it unless you hand post-PR watching or an explicitly granted merge to `ship`.

Small change? Skip the loop and name `tdd`, `code-review` or `verify` directly.

## Start here: web app or open-source PR

- **New web app:** run `workplace` to write the plan-only `docs/workplace-plan.md` (product surface, chosen stack and exact commands, trust-environment files, evidence plan) and hand it to `grill-me`/`loop`. `product-ui` runs fast/deep look intake, brief-derived directions, contrast-checked tokens (with `--tailwind`/`--tonal` bridges), an editable `prototype/index.html` with the reusable kit, asset manifest and principle-based art/motion, restored existing-page/runtime/design-system tools, floor-versus-taste slop lint and 1440/390/320/200% screenshot proof with critique proxies; the loop copies the approved prototype into the real stack. Compose it with `browser-verify` for flow video, console/network logs, accessibility tree, trace and Core Web Vitals. `check-evidence.sh --tier ui` refuses a claim without a visual plus log artifact.
- **External open-source PR:** run `contribute`: read `CONTRIBUTING`, the PR template, CI config and commit history; run the repo's baseline before editing; keep the diff inside the issue; prove with the repo's own checks and evidence; open in the repo's format; fix CI/review comments without scope creep. The first external push/PR asks the human in the normal profile; auto/yolo allows task-safe pushes and PRs. Use `ship` to watch an open PR and `handoff` to resume an old PR or branch with credit intact.
- **Hosts:** omp is fully verified (skills, hooks, launchers, role routing). Plain Markdown hosts use the plain-skills path and are unverified for role routing. Zero-network fallback stays `sh install.sh <dir>`.

## Results (2026-12-15)

Real-model adherence, DeepSeek `deepseek-v4.1-flash`, n=11: **11/11**. The probe answered for every role.

Benchmark, DeepSeek `deepseek-v4.1-flash`, 3 replicates per arm, both tasks, both arms pass every acceptance check. The environment arm loads only the installed kit skills; vanilla loads no skills, rules or context files. The prompt names no skill, so routing is measured. Directional, one model.

| Task | Runs | Acceptance | Environment | Vanilla | Tokens, env/vanilla |
| --- | --- | --- | --- | --- | --- |
| 1, greenfield app | 3 | 3/3 both | 1.11M tokens, 284.9 s, $0.030 | 1.39M, 293.0 s, $0.034 | 0.80 |
| 2, existing app | 3 | 3/3 both | 1.25M, 352.4 s, $0.031 | 1.92M, 366.9 s, $0.046 | 0.65 |

Both tasks saved tokens at equal acceptance; no cell hit the overbuild guard (>30% more tokens with the same acceptance). The earlier n=1 smoke (2026-12-14) is history: task 1 lost 1.95M to 0.54M, task 2 saved 1.66M to 2.45M; the prompt changed since then, so do not compare across runs. The second family is unmeasured: free Reflection failed acceptance in 3 s and Gemini Flash was stopped on cost. Wall is one machine, contention included. Sources: `dev/benchmark/runs/v2-task1-deepseek-both/`, `dev/benchmark/runs/v2-task2-deepseek-both/`; rules in `dev/benchmark/CHECKLIST.md`.

## Install

```bash
sh install.sh ~/.omp/agent/skills
sh install.sh --list
sh install.sh --uninstall ~/.omp/agent/skills
```

`--no-omp` skips the omp hooks and launchers, `--force` replaces an existing folder. Plain folders, no symlinks, no network. Five minutes from here: [`docs/QUICKSTART.md`](docs/QUICKSTART.md).

Portability: omp - skills and extras verified, role routing flags verified; any other host - plain Markdown, role routing unverified.

## Use it

Say **grill me about \<feature\>**, answer the rounds, approve the spec, say **build it**. `loop` plans, builds test-first, reviews and verifies. If the context is lost, point the next session at the spec and `docs/specs/<slug>.log.md`; that is the handoff.

On a normal request, `auto-route` checks the installed skills, shows the matching skill(s) with a one-line reason, waits for your yes unless you named the skills, then applies them. Every skill also runs when you name it:

`grill me about X` -> `grill-me` · `plan this spec` -> `planning-and-task-breakdown` · `build task 2 test-first` -> `tdd` · `review this branch` -> `code-review` · `audit this repo at its project scale` -> `audit` · `try to break this diff` -> `interrogate` · `does this work?` -> `verify` · `run a maintenance chore` -> `routines` · `critique this draft spec or artifact and debate it` -> `council` · `why is this failing?` -> `diagnosing-bugs` · `watch and finish this PR` -> `ship` · `pick up or close an old PR or thread` -> `handoff` · `clean this prose` -> `unslop` · `make this copy sound human` -> `humanizer` · `plan or critique marketing copy` -> `marketing-council` · `this keeps happening` -> `retro` · `which skill do I use?` -> `router` · `plan a workplace for this repo for agents` -> `workplace`.

### Start helpers

| Goal | Start with | Say |
| --- | --- | --- |
| Plan an existing or empty repo for agents | `workplace` | `Plan a workplace for this repo for agents.` Approve `docs/workplace-plan.md` first. |
| New site or product from zero | `workplace` -> `grill-me` -> `loop` | Approve the plan, then `Grill me about docs/workplace-plan.md.` Seed spec defers task decisions; `loop` re-grills before each deferred task. |
| Vague change in an existing repo | `grill-me` -> `loop` | `Grill me about <feature>.` Answer the rounds, approve the spec, then `Use loop on docs/specs/<slug>.md.` |
| Draft spec or finished artifact needs a multi-perspective critique | `council` | `Run council on this draft spec before approval.` or `Run council on this artifact.` |
| Repo or artifact needs a project-scale audit | `audit` | `Audit this repo at its project scale.` |
| Spec or selected issue to implement | `loop` | `Use loop to implement <issue/feature>; open the PR and run ship in ready mode.` |
| Open PR needs CI watching, fixes or rebase | `ship` | `Use ship on PR #<n> in ready mode. Do not merge.` |
| Merge after the gate is green | `ship` | Only on your explicit request: `Use ship to merge PR #<n> once the merge gate takes. Full send.` |
| Old or someone else's PR, branch or thread | `handoff` | `Pick up <PR/branch/thread> and check whether it should continue, be reworked or closed.` |
| External open-source contribution | `contribute` | `Use contribute on <repo>#<issue>.` Fix review comments on the same branch; use `ship` for CI watching. |
| Unsure which skill applies | `router` | `Which skill do I use for <task>?` |

`ship` grants no permissions: the normal profile asks before pushing or merging; an auto/yolo profile allows task-safe branch pushes and PR actions, and merging still needs your explicit request.

### Use it without installing

No download or skill loader is needed. Copy the method into any plain chat:

1. Restate the goal in plain language and wait for a yes: who it is for, what changes, what stays, what done looks like.
2. Interview in rounds, one recommended answer per question. Facts come from the repo or primary sources; decisions are yours and recorded under your name.
3. Write the spec to a file (or paste it in chat) with one command that proves done. Approve before code. Start draft; ready only after you say yes.
4. Plan small tasks with owned paths and a verify command each; no same-wave path overlap. Test first: red, minimal green, repeat.
5. Ask for the exact command and its exit code, then the artifact: run the CLI or API with a real input, open the UI, take the screenshot. "It compiles" is not proof.
6. When a mistake repeats, change the repo: architecture, type, lint, test, hook, then docs. Not a longer prompt. Migrate callers and delete the old way.
7. Keep state in files in the repo, not in chat. Resume from the spec and the last green check.

That is the working psychology: your decisions are signed, the agent prepares and proves; architecture beats checks, checks beat prose; show evidence, not assertions; prefer the smallest change that passes the strongest gate; migrate in place with oracle tests frozen rather than a big-bang rewrite; let the agent read and verify more than it writes. The skills only make these habits repeatable.

## Skills

41 skills: 22 adapted from eight MIT-licensed packs, 19 original. No skill count cap; add a skill only for a distinct job with a test.

- **Spec and build:** `grill-me`, `in-your-own-words`, `planning-and-task-breakdown`, `tdd`, `ponytail`, `split-build`, `swarm`, `bootstrap`, `workplace`, `contribute`, `prototype`, `domain-modeling`.
- **Review and prove:** `code-review`, `audit`, `slop-audit`, `interrogate`, `debate`, `council`, `verify`, `browser-verify`, `product-ui`, `security-review`, `diagnosing-bugs`, `retro`, `create-verification-skill`.
- **Delivery and handoff:** `ship`, `handoff`, `brag` (short shareable launch video with music, motion, a product-grounded visual world and copy; Hyperframes, FFmpeg and Node 22 are required only when invoked).
- **Learn and write:** `research`, `teach`, `socratic-tutor`, `unslop`, `humanizer`, `marketing-council`, `writing-for-agents`, `principles`.
- **Run:** `loop`, `router`, `auto-route`, `agent-lab`, `routines`.

Adapted copies with local edits: `brag`, `code-review`, `create-verification-skill`, `diagnosing-bugs`, `domain-modeling`, `grill-me`, `humanizer`, `in-your-own-words`, `interrogate`, `marketing-council`, `planning-and-task-breakdown`, `ponytail`, `research`, `retro`, `tdd`, `teach`, `writing-for-agents`. The other five adapted copies are unmodified; [`NOTICE.md`](NOTICE.md) lists every source and the change policy.

## What it writes

`docs/specs/<slug>.md` (the spec and task list), `<slug>.log.md` (what the loop did and left for next time), `CONTEXT.md`, `decisions.md`, `mistakes.md`, `program.md` (the multi-feature orchestrator table), an optional `feature-map.md`, and `workplace-plan.md` (the plan `workplace` writes for approval, then hands off to `grill-me`/`loop` to execute). Files appear when there is something to write. During an active loop the spec, log and scratch are local-only and deleted after the user's `good` before the PR; `docs/evidence/<slug>/` is the committed PR-proof exception and the PR body carries the resume after cleanup.

## The gate

```bash
sh verify.sh
```

Runs the skill budgets, install, model policy, change safety, review panel, retro, tracker, feature-map, eval, benchmark plan, release scripts and both guard suites. The git pre-commit hook and CI run the same command. `dev/eval/` holds the deterministic cases and the on-demand adherence suite; `dev/benchmark/` holds the tasks, raw runs and checklist.

## Releases

A green `verify` on `main` cuts the next release automatically: it prepends a generated `CHANGELOG.md` entry, opens and merges the release PR, tags the version and publishes the release. The PR's explicit `release:*` label overrides the bump; without one, `scripts/release-suggest.sh` reads commits since the latest tag and recommends a bump (breaking change `!:`/`BREAKING CHANGE:` → `release`, `feat` → `major`, maintenance → `minor`). `release:skip` suppresses the release. The current semantics are intentional: `patch`/`minor` bump x.y.z+1; `major` bumps x.y+1.0 and zeroes z; `release` bumps x+1.0.0. The latest `vX.Y.Z[-pre]` tag is the base; the changelog commit is `[skip ci]`, so it does not release itself. Stable `v1.0.0` shipped 2026-12-28; while a prerelease latest tag is highest, automatic releases stay suppressed. Manual dispatch still accepts `patch|minor|major|release|stable` (use `stable` to drop a prerelease suffix).

## Compared

- **pstack** has a broader catalogue (architecture scans, triage, formal verification) and is runtime-specific.
- **`mattpocock/skills`** has the upstream spec-to-ticket pipeline but no `docs/` state, gate or benchmark kit.
- **This set** is the whole loop from request to verified done in one small, portable install. Breadth is smaller by design; the results above are the evidence, including the loss.

## Attribution

MIT; see [`LICENSE`](LICENSE). Each copied skill names its upstream repo, commit and changes; [`NOTICE.md`](NOTICE.md) lists every source and [`licenses/`](licenses/) holds the texts. What is still open: [`TODO.md`](TODO.md).
