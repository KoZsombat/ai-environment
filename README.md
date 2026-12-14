# ai-environment

**Grill a problem into a spec. Approve it. One interactive loop builds, tests, reviews and proves it.**

Twenty-four plain `SKILL.md` folders, seven original, seventeen adapted from four MIT-licensed packs (`tests/skills-test.sh` enforces the count; `NOTICE.md` lists the sources). Rules, memory, a vendored starter, eval, a pre-commit gate and model routing.

## What it is, and what it is not

**It is:** the daily operating loop for a medior fullstack or dev-tools developer. Grill, spec, plan, build test-first, review, verify, learn, prototype, research, clean up prose, fan out parallel work.

**It is not:**

- a codebase initializer beyond the vendored starter, a security process or CI generator. ShipLARP owns the high-trust environment: lint rules, verification CLI, CI gate, `AGENTS.md`, codebase transformation.
- a pile of TypeScript, React, frontend or framework best-practice skills. Those are project-specific and are deliberately absent.
- a shell orchestrator. The loop is interactive, so it can ask you a question when one is needed.

## The flow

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

1. **`grill-me`** interviews you in rounds until every branch is resolved, then writes `docs/specs/<slug>.md` with one `ACCEPT:` command.
2. **You approve the spec.** `Status: ready` is the gate.
3. **`planning-and-task-breakdown`** orders the work into small verifiable tasks.
4. **`loop`** builds one task at a time with `tdd`. On a non-trivial change, `split-build` puts the tests and static checks in a different agent's hands, authored from the spec before the implementation. When tasks are independent and the runtime has subagents, `swarm` fans them out; otherwise it works serially.
5. **`code-review`** reviews the diff on two axes: standards and spec. `interrogate` attacks a finished diff; `debate` attacks the decision before or after it.
6. **`verify`** runs the `ACCEPT` command, the project's checks, then the real artifact.
7. **Done** is `ACCEPT` exiting 0 plus a passing `verify`, not the agent saying so.

### What `verify` and `code-review` actually do

| | `verify` (runs) | `code-review` (reads) |
| --- | --- | --- |
| Job | Prove the change works | Review the diff and the evidence |
| Static | lint, format, typecheck, compile, build, dependency graph | Checks that static checks ran |
| Tests | unit, property, fuzz, contract, integration, e2e, regression, smoke, benchmark, security and formal checks, chosen by risk | Checks that each changed behavior has a check at the right layer |
| Runtime | CLI/API with a real input; UI in a real browser, ideally Chrome DevTools Protocol; screenshot, video or feature-map path | Checks the screenshot, video or feature-map path exists |
| MCP | Contract test plus one real client call when the change touches an MCP server or tool | Flags a missing MCP/contract check |
| Limits | Runs what the repo has, then the real artifact; does not invent a suite | Does not run the suite; a missing check is a finding sent back to `verify` |

The full menu is `skills/verify/references/verification-ladder.md`. It is a menu, not a checklist: a typo gets lint and one focused test; a schema, a public API, an MCP tool or a UI flow gets the deeper rungs. Deploy, release and post-release gates belong to CI and the platform, not to this skill.

Small change? Skip the ceremony. Planning budget = probability the decision changes x cost to change it. A typo gets a test and a commit; a schema gets a spec.

## Skills

Seventeen adapted, seven original.

Adapted copies with local edits: `code-review`, `create-verification-skill`, `diagnosing-bugs`, `domain-modeling`, `grill-me`, `interrogate`, `planning-and-task-breakdown`, `research`, `retro`, `tdd`, `teach`, `writing-for-agents`. The other five adapted copies are unmodified; `NOTICE.md` lists every source and the change policy.

| Skill | Use it when | Source |
| --- | --- | --- |
| `loop` | A feature needs the full path from request to verified done | original |
| `verify` | Before saying done, or when asked "does this work?" | original |
| `router` | Ask which skill applies; it names one and starts nothing | original |
| `grill-me` | A request is vague or non-trivial; absorbs `grilling` | mattpocock/skills |
| `domain-modeling` | A term is fuzzy or a decision is hard to reverse | mattpocock/skills |
| `writing-for-agents` | Editing a skill, `AGENTS.md`, or a pointer doc | mattpocock/skills |
| `planning-and-task-breakdown` | A spec needs small ordered tasks | addyosmani/agent-skills |
| `tdd` | Build test-first in vertical slices | mattpocock/skills |
| `split-build` | One agent writes code, a different agent writes the tests and static checks | original |
| `code-review` | Review a branch, PR or WIP on two axes | mattpocock/skills |
| `interrogate` | A finished diff needs fresh-context adversaries | pstack |
| `debate` | A decision is expensive to reverse, or I sound too confident | original |
| `diagnosing-bugs` | A failure, flake or surprise | mattpocock/skills |
| `prototype` | A UI or logic direction is unclear | mattpocock/skills |
| `research` | A docs or API question needs primary sources | mattpocock/skills |
| `teach` | You want to understand a topic over sessions | mattpocock/skills |
| `socratic-tutor` | You want to be quizzed or drilled to mastery | janestreet/agent_skills |
| `unslop` | Prose has AI tells or filler | pstack |
| `swarm` | Independent slices or a race need parallel workers | pstack |
| `principles` | A design or diff decision needs a rule | pstack + Dex Horthy |
| `retro` | A mistake repeats; turn it into a gate | pstack + mattpocock |
| `create-verification-skill` | A repo has no scripted way to drive the real app | pstack |
| `bootstrap` | An empty directory needs the starter, its gates and a first commit | original |
| `agent-lab` | A repo needs a hand-built agent loop with a trace | original |

`loop/references/pr.md` is a reference for the PR body, not a skill. `grill-me` absorbs the upstream `grilling` body; `loop` absorbs the spec, build and PR orchestration. Every skill is reachable by its name; there are no generated command files to keep in sync. `router` answers only when you ask which skill applies, and it never starts the work.

## State

Project memory lives under `docs/`; the teaching workspace lives under `learning/`:

```text
docs/
  specs/<slug>.md          the spec and task list
  specs/<slug>.log.md      what the loop did, checked and left for next time
  specs/<slug>.plan.md     the plan, only when the spec is already long
  CONTEXT.md               term, meaning and trap
  CONTEXT-MAP.md           path -> context file, when the repo has several contexts
  EXEMPLARS.md             pattern -> golden file -> the commit that proved it
  decisions.md             append-only decision log
  mistakes.md              agent failures -> gates
  CONSTRAINTS.md           the quality floor `code-review` checks
  dispatch.md              role resolution, fallbacks and the host capability matrix
  feature-map.md           synced-at <sha>; features -> paths -> user paths -> evidence
  research/<slug>.md       cited research notes
  security.md              allowlists, approvals, checkpoints, injection
learning/                  generated by teach
  MISSION.md               why this matters, dated
  RESOURCES.md             trusted sources
  lessons/                 one self-contained lesson per file
  learning-records/        what actually stuck
```

Create files lazily: a file appears when there is something to write. The spec and log are the handoff; a fresh session resumes from them. `teach` creates `learning/` when you ask for a topic.

`docs/EXEMPLARS.md` names the golden file for each pattern: read the row before writing that pattern, promote a row only after the change passed `verify` and `code-review`, and prune a row whose file changed after `synced-at`. A stale row warns; it never fails a build. In a repo with several bounded contexts, `docs/CONTEXT-MAP.md` maps a path to its context file and the longest match wins.

## Gates

One command:

```bash
sh verify.sh
```

It runs `tests/skills-test.sh` (budgets, frontmatter, source lines, README index, reference reachability, rules length), `tests/models-test.sh` (role-table schema, role references, fallback chains, diversity), `tests/install-test.sh`, `tests/change-safety-test.sh`, `tests/review-panel-test.sh`, `tests/retro-test.sh`, `tests/tracker-test.sh`, `tests/feature-map-test.sh` (a stale feature map warns and exits 0), `tests/usage-test.sh` (sums an omp `--mode json` log into tokens, cost and wall), `tests/t12-test.sh` (the starter instantiates, commits and passes its own gate), `eval/selftest.sh` (the eval harness green and red paths), `eval/coverage-test.sh` (one case per task T1–T12), the 12-cell benchmark plan, the agent-lab mock-model test and both guard suites.

- `hooks/pre-commit` runs `verify.sh`, or `VERIFY_CMD` when set. It is installed at `.git/hooks/pre-commit` on this machine; `.github/workflows/verify.yml` runs the same command in CI.
- `eval/cases.jsonl` holds one machine-checked case per epic task T1–T12 plus e1–e5. `eval/coverage-test.sh` fails when a task has no case. `eval/run.sh` runs them in a temp repo; set `AGENT_CMD`, for example `AGENT_CMD='omp -p' sh eval/run.sh`. A case can script `turns`, overlay a per-case `fixture` and declare `forbid` commands that must fail; each run writes `eval/.artifacts/<id>.md`, and `eval/bin/gh` is an offline logging stub.
- `eval/adherence.jsonl` is the routing and process-adherence suite: natural prompts to the expected skill, then brief-before-spec, failing test before code, no push without approval, a one-family refusal and a skill that needs no `docs/` state. It runs on demand only, never from `verify.sh`. `AGENT_CMD='omp -p' EVAL_MODEL=<id> sh eval/adherence.sh` records `eval/results/<date>/` with the model id, n and pass rate. `sh eval/adherence.sh --dry-run` uses the fake agent and writes a record labelled `unmeasured`; the current record is [`eval/results/2026-12-14/adherence-unmeasured.json`](eval/results/2026-12-14/adherence-unmeasured.json) (n=11, dry-run only, no model was called).
- `docs/CONSTRAINTS.md` is the quality floor `code-review` reads.
- `rules/repo-AGENTS.md` is the per-repo rules template.
- `models.md` is the routing policy, a measured model card, the human role panels and the machine-readable role table.
- `docs/dispatch.md` is how a skill requests and resolves a role, what it discloses, when it refuses, and which hosts are verified.
- `scripts/models-check.sh` validates the role table; `--probe` is opt-in and never runs in `verify.sh` or `install.sh`.
- `scripts/usage.sh [log]` reads an omp `--mode json` event log from a path or stdin and prints `tokens <n> cost <usd> wall <seconds>`; a missing or malformed log exits non-zero.
- `extras/omp/hooks/pre/guard.js` is an optional omp guard: secret reads, destructive commands and writes outside the project.

## Benchmark: prompting vs environment

Same task, same model, same prompt, fresh sessions. **Vanilla** disables skills, rules and context files. **Environment** is the skills and rules installed at the time. Both build and pass the same 14 acceptance checks, including `npm test` and a Playwright browser flow.

This table is **one run per arm (n=1)**, model `deepseek/deepseek-v4.1-flash`, task 1, recorded 2026-12-13. The [run record](benchmark/runs/README.md) names the sources; raw metrics are [`vanilla/metrics.json`](benchmark/runs/vanilla/metrics.json) and [`environment/metrics.json`](benchmark/runs/environment/metrics.json). Treat every delta as a direction, not a result. The v2 matrix—3 replicates × 2 models × 2 tasks, with task 2 changing an existing app—has a plan and a checklist but no recorded run yet; see [Benchmark v2](#benchmark-v2).

| Metric | Vanilla | Environment | Change |
| --- | --- | --- | --- |
| Runs (n) | 1 | 1 | n=1 |
| Wall time | 625.0 s | 365.6 s | **-41.5%** |
| Turns | 94 | 55 | -41.5% |
| Tool calls | 120 | 69 | -42.5% |
| Successful skill reads | 0 | 2 | `tdd`, `verify` |
| Input tokens | 113,630 | 61,660 | -45.7% |
| Output tokens | 48,637 | 35,788 | -26.4% |
| Cache-read tokens | 7,078,144 | 2,070,144 | **-70.8%** |
| Total tokens | 7,240,411 | 2,167,592 | **-70.1%** |
| Cost | $0.0675 | $0.0369 | **-45.3%** |
| Build | 21.7 s | 6.0 s | -72.4% |
| Acceptance | 14/14 | 14/14 | equal |
| Source | 20 files, 2,246 lines | 23 files, 2,647 lines | +17.9% lines |

### Code quality indicators

Static pass over the app source, excluding `node_modules`, `.next`, `data` and compiled test output.

| Indicator | Vanilla | Environment |
| --- | --- | --- |
| Source lines (excl. tests) | 807 | 754 |
| Test lines | 178 | 138 |
| Test cases | 6 | 7 |
| Test / source line ratio | 0.22 | 0.18 |
| `any` | 0 | 0 |
| Suppressions | 0 | 0 |
| TODO/FIXME | 0 | 0 |
| `console.log` | 0 | 0 |
| Static flags per 1k source lines | 0.0 | 0.0 |
| Largest source file | 363 lines | 360 lines |
| API routes | 6 | 6 |
| Transaction sites | 5 | 5 |
| Dependencies | 7 | 7 |
| TypeScript strict | yes | yes |

Both are clean on the static flags. The environment has 53 fewer source lines and one more test case; its lower test-to-source ratio comes from a shorter test file, not weaker coverage claims. Neither app uses `any`, suppressions, TODOs or `console.log`.

**What the trace shows**

- The environment agent read `skill://tdd` and `skill://verify` before implementing. The vanilla agent searched for the skills, then got `Unknown skill: tdd` and `Unknown skill: verify` because they were disabled.
- In this one run the environment spent 70.1% fewer tokens and 41.5% less wall time for the same 14/14 result. Output tokens fell 26.4%.
- Both added unit tests and a working UI. The environment app is slightly larger because it keeps compiled test output under `dist-test/` alongside the TypeScript source.
- Confound: the environment chose Next.js 16.5.1 with Turbopack; vanilla chose Next.js 15.5.29. Build time reflects that as well as the code.
- One run per arm. Model nondeterminism applies; treat the numbers as a direction, not a repeated result.

### Screenshots

| Vanilla | Environment |
| --- | --- |
| ![vanilla initial](benchmark/evidence/vanilla/01-initial.png) | ![environment initial](benchmark/evidence/environment/01-initial.png) |
| ![vanilla after transfer](benchmark/evidence/vanilla/02-after-transfer.png) | ![environment after transfer](benchmark/evidence/environment/02-after-transfer.png) |

Mobile evidence: [vanilla](benchmark/evidence/vanilla/03-mobile.png) · [environment](benchmark/evidence/environment/03-mobile.png). API state: [vanilla](benchmark/evidence/vanilla/api.json) · [environment](benchmark/evidence/environment/api.json).

### Workflow and raw data

- Prompt: [`benchmark/PROMPT.md`](benchmark/PROMPT.md); task: [`benchmark/TASK.md`](benchmark/TASK.md).
- Vanilla workflow: [`benchmark/runs/vanilla/workflow.md`](benchmark/runs/vanilla/workflow.md); metrics: [`metrics.json`](benchmark/runs/vanilla/metrics.json); acceptance: [`acceptance.json`](benchmark/runs/vanilla/acceptance.json); app: [`app/`](benchmark/runs/vanilla/app/); event stream: [`omp.jsonl.gz`](benchmark/runs/vanilla/omp.jsonl.gz).
- Environment workflow: [`benchmark/runs/environment/workflow.md`](benchmark/runs/environment/workflow.md); metrics: [`metrics.json`](benchmark/runs/environment/metrics.json); acceptance: [`acceptance.json`](benchmark/runs/environment/acceptance.json); app: [`app/`](benchmark/runs/environment/app/).
- Static quality data: [`benchmark/quality.json`](benchmark/quality.json).

Reproduce the one-run table:

```bash
npm install --prefix benchmark
python benchmark/run.py --task 1 --model deepseek/deepseek-v4.1-flash --label vanilla --mode vanilla
python benchmark/run.py --task 1 --model deepseek/deepseek-v4.1-flash --label environment --mode both
python benchmark/workflow.py vanilla environment
node benchmark/screenshots.mjs --label vanilla
node benchmark/screenshots.mjs --label environment
python benchmark/quality.py
```

The optional omp guard is not installed for the benchmark, so the vanilla arm stays vanilla.

### Benchmark v2

The v2 matrix is 3 replicates × 2 models × 2 tasks = 12 cells. Task 2 starts from the checked-in task-1 app and adds overdraft limits, so it measures change work as well as a greenfield build. Both arms get the same task text, fixture and harness.

```bash
python benchmark/run.py --plan          # prints the 12 cells; calls no model
python benchmark/run.py --task 2 --model <id> --mode vanilla --replicates 3 --label <label>
python benchmark/run.py --task 2 --model <id> --mode both --replicates 3 --label <label>
python benchmark/report.py benchmark/runs/<vanilla-label> benchmark/runs/<environment-label>
```

`report.py` prints each arm's acceptance pass rate next to its median wall time and token count, with the shared model id and run count. [`benchmark/CHECKLIST.md`](benchmark/CHECKLIST.md) gates publication; a row without evidence means the number stays unpublished. No v2 run is recorded in this repository yet, so no v2 number is quoted here.

### Measured runs (2026-12-14)

Smoke benchmark, DeepSeek `commandcode/deepseek/deepseek-v4.1-flash`, one replicate per arm. Claude is unmeasured; the quota was not available.

| Task | Arm | Acceptance | Tokens | Wall | Cost |
| --- | --- | --- | --- | --- | --- |
| 1 | environment | 14/14 | 1,953,219 | 327.5 s | $0.039542 |
| 1 | vanilla | 14/14 | 537,135 | 151.7 s | $0.015201 |
| 2 | environment | 19/19 | 1,659,242 | 223.0 s | $0.027266 |
| 2 | vanilla | 19/19 | 2,451,732 | 278.0 s | $0.044636 |

Sources: `benchmark/runs/smoke-deepseek-t1/`, `benchmark/runs/smoke-deepseek-t1-vanilla/`, `benchmark/runs/smoke-deepseek-t2/`. n=1; wall includes machine contention.

Adherence, DeepSeek, n=11: **11/11** (1.0), re-run after routing prompts were scoped to this repo's skill catalog and the brief case stopped accepting a spec without the template order. Source: `eval/results/2026-12-14/adherence-commandcode-deepseek-deepseek-v4.1-flash.json`.

Model probe: every role's model answered; source `eval/results/2026-12-14/models-probe.txt`.

## Maintenance

- `sh scripts/prune-specs.sh --delete` removes done specs and their logs after the PR merges.
- `sh scripts/check-upstream.sh` compares the four pinned upstream commits with their remotes.

## Context budget

- 24 skills, 17 adapted and 7 original. Fewer descriptions than a full pack.
- A description is 35 words or fewer; a body is 150 lines or fewer.
- Reference material (examples, formats, the agent-lab loop) loads only when its skill points at it.
- Bulk work goes to subagents when available; the main thread keeps summaries, not raw output.
- No always-loaded project rules beyond the optional `rules/global.md` (under 20 lines).
- `tests/skills-test.sh` enforces the count, description words, body lines, README index, reference links and portability tokens.
- `tests/models-test.sh` enforces the role-table schema, skill role references, fallback chains and two-family diversity roles.
- Editing the set: `docs/authoring.md` has the frontmatter, budget and portability rules.

## Install

The supported path is `install.sh`. Shortest first, one command and no flags:

```bash
sh install.sh ~/.omp/agent/skills
```

That copies all skills, `NOTICE.md` and `licenses/` into `<skills-dir>/_attribution/`, plus the runtime extras. Then, only if you want them:

```bash
sh install.sh ~/.omp/agent/skills --rules ~/.omp/agent/RULES.md
sh install.sh --uninstall ~/.omp/agent/skills
sh install.sh --list
```

Five minutes from here to a first skill: `docs/QUICKSTART.md`.

By default the script also installs the omp extras: profiles into `~/.omp/profiles`, the guard into `~/.omp/agent/hooks/pre`, and `omp-normal`/`omp-auto` launchers into `~/.local/bin`. `--no-omp` skips them; `OMP_HOME` and `OMP_BIN` move those targets. `--rules` writes exactly the file you name. No symlinks, no runtime settings, no network. An existing skill folder is left alone unless you pass `--force`; extras are overwritten only when identical or with `--force`. `--list` prints the skill count, every skill name and every registered hook: the omp pre-tool guard, the Claude Code `PreToolUse` guard and the git pre-commit gate. `--uninstall` removes files it wrote and the directories it created once they are empty.

`npx skills add <owner/repo>` also works: the skills CLI discovers the flat `skills/<name>/SKILL.md` layout ([discovery rules](https://github.com/vercel-labs/skills/blob/main/docs/creating-skills.md#skill-discovery), checked 2026-12-14). Or copy by hand: `cp -r skills/* <your-skills-dir>/`.

Portability: omp - skills and extras verified, role routing flags verified; Claude Code - extras install verified, skills and role routing unverified; any other host - plain Markdown, role routing unverified.

The kit files are used in place: `verify.sh`, `eval/`, `hooks/pre-commit`, `models.md`, `docs/`, `rules/repo-AGENTS.md` and `templates/` (the vendored starter `bootstrap` copies).

## Use it

After `install.sh` has copied the skills into your runtime, a repo needs no other setup. State is created under `docs/` when a skill first writes it.

### Start the loop

1. Say **grill me about \<feature\>**, or name `grill-me`. Answer the rounds. It writes `docs/specs/<slug>.md`.
2. Read the spec's `ACCEPT:` line and approve it. `Status: ready` is the only gate `loop` needs.
3. Say **build it**, or name `loop`. It plans, builds one task at a time with `tdd`, reviews with `code-review`, and proves with `verify`. If the context is lost, point the next session at the spec and `docs/specs/<slug>.log.md`; that is the handoff.

Small change? Skip `loop`: name `tdd`, `code-review` or `verify` directly.

### Use one skill at a time

Every skill runs when you name it; its description also lets the runtime auto-invoke it. The table above is the full set. The phrases that route most often:

`grill me about X` -> `grill-me` · `plan this spec` -> `planning-and-task-breakdown` · `build task 2 test-first` -> `tdd` · `review this branch` -> `code-review` · `try to break this diff` -> `interrogate` · `debate redteam @diff` -> `debate` · `does this work?` -> `verify` · `why is this failing?` -> `diagnosing-bugs` · `clean this prose` -> `unslop` · `this keeps happening` -> `retro` · `make verify work in this repo` -> `create-verification-skill` · `bootstrap this directory` -> `bootstrap` · `build an agent lab` -> `agent-lab` · `which skill do I use?` -> `router`.

For a docs question use `research`; to learn a topic use `teach`; to be drilled use `socratic-tutor`; to pin a term or a decision use `domain-modeling`; to pick a direction use `prototype`; when a fan-out is safe use `swarm`; when a design rule is unclear use `principles`; when editing a skill or `AGENTS.md` use `writing-for-agents`.

## Compared with pstack and Matt's pack

Three axes matter more than a feature count: breadth, on-ramp, and evidence.

| Axis | This set | pstack (`cursor/plugins`) | `mattpocock/skills` |
| --- | --- | --- | --- |
| Breadth | 24 skills: 7 original and 17 adapted from four MIT packs (`tests/skills-test.sh`, `NOTICE.md`). Deliberately no stack, framework or runtime-specific skills. | A larger catalogue with features this set does not ship: architecture scans, triage, formal verification, a technical-writing standard and candidate arenas (`future.md`). Many skills assume the Cursor plugin runtime. | General engineering and productivity skills with a spec/ticket pipeline this set lacks (`to-spec`, `to-tickets`, `wayfinder`), and no operating kit. |
| On-ramp | `sh install.sh <skills-dir>` copies plain folders; no network, symlinks or runtime settings. `tests/install-test.sh` runs in `sh verify.sh` and in `.github/workflows/verify.yml`. Install time: not measured. | Setup is runtime-specific and pulls a pack; compare its install instructions before adopting. | Installed by the pack's own mechanism; no local install test is part of this repo's gate. |
| Evidence | `eval/cases.jsonl` covers T1–T12; `eval/adherence.jsonl` covers routing and process behavior. Recorded evidence today: a 1-run-per-arm benchmark (`n=1`, `deepseek/deepseek-v4.1-flash`, 14/14 acceptance in both arms) and an unmeasured dry run of the adherence suite (`n=11`, 11/11 with the fake agent). A measured real-agent adherence pass rate and a v2 benchmark are not recorded yet. | The upstream repos publish their own docs and examples; this repo did not run or record a comparison against them. | Same: no comparative run is recorded here. |

**When to prefer them.**

- Prefer `pstack` when you want its broader catalogue, especially architecture scanning, triage, formal verification or technical-writing guidance, and you are already on its runtime. This set does not try to match that breadth.
- Prefer `mattpocock/skills` when you want the upstream spec-to-ticket workflow and you do not need `docs/` state, gates, eval and a benchmark harness.
- Prefer this set when you want the whole operating loop from a vague request to verified done in one installable kit: gates, `docs/` memory, eval cases, a benchmark checklist and no runtime-specific fields. Breadth is smaller by design; evidence is thinner than the size of the claim, and the records above say so.

## ShipLARP, and working without it

**What I want from ShipLARP:** a repo that starts with a non-interactive build, lint, format and test command named in `AGENTS.md`; a CI gate that runs the same commands; a secrets and destructive-command guard; one deterministic `verify` entry point, so `verify` calls it instead of rediscovering the repo; a feature map or generated verification skill per app; and, later, the issue-tracker bridge for `docs/specs/`. It should not install project-specific stack skills into this set.

**Can this work without it?** Yes, with less enforcement. `verify` names the missing check and proposes the cheapest one; it does not invent a suite. Run `create-verification-skill` once per repo to generate the project-local driver and `docs/feature-map.md`. Put the repo's real commands in `AGENTS.md`. When a mistake repeats, `retro` turns it into a lint, test or CI gate. The gap is that nothing enforces those gates for you, and review plus verification depend on the agent and the human following the process.

## Attribution

The repo itself is released under the MIT license; see `LICENSE`. Each copied skill starts with a source line naming the upstream repo, commit, license and changes. `NOTICE.md` lists every source; `licenses/` holds the full MIT texts. The pinned commits are in `NOTICE.md`.

## Why these skills

- `grill-me`, `domain-modeling`, `tdd`, `code-review`, `diagnosing-bugs`, `prototype`, `research`, `teach`, `writing-for-agents` from mattpocock/skills: the alignment, vocabulary, test and review disciplines.
- `planning-and-task-breakdown` from addyosmani/agent-skills: small tasks, vertical slices, dependencies.
- `unslop`, `swarm`, `principles`, `interrogate`, `retro`, `create-verification-skill` from pstack: less slop, fearless parallelism, short rules, adversarial review and project-local proof.
- `socratic-tutor` from janestreet/agent_skills: one question at a time, levels 0-5, spaced review.
- Dex Horthy's "12 Rules for a Software Factory That Doesn't Ship Slop" (https://www.youtube.com/watch?v=-NFMsM2y0Vk): expected-pain planning, run the artifact, deterministic anti-slop gates, human review of a stake-dependent subset.
- Cindy Sridharan's testing taxonomy and Lauren Tan's "All Code Is Slop (Except Mine)" (https://www.youtube.com/watch?v=O_zcc6Xl12g): the verification ladder, runtime verification, the feature map, and Chrome DevTools Protocol as the UI evidence path.

## Open questions

- Do `debate redteam` and `interrogate` stay separate, or does one absorb the other?
- Should the adherence suite get a measured real-agent baseline before the next prompt change?
- Which v2 benchmark cell gets run first, and does the current checklist survive the first failure?
- Should `loop` hand off to an issue tracker, or stay local until ShipLARP owns that seam?

What is still missing: [`future.md`](future.md).
