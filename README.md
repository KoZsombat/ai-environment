# ai-environment

**Grill a problem into a spec. Approve it. One interactive loop builds, tests, reviews and proves it.**

Twenty-one plain `SKILL.md` folders, four original, seventeen adapted from four MIT-licensed packs. Rules, memory, eval, a pre-commit gate and model routing.

## What it is, and what it is not

**It is:** the daily operating loop for a medior fullstack or dev-tools developer. Grill, spec, plan, build test-first, review, verify, learn, prototype, research, clean up prose, fan out parallel work.

**It is not:**

- a codebase initializer, security process or CI generator. ShipLARP owns the high-trust environment: lint rules, verification CLI, CI gate, `AGENTS.md`, codebase transformation.
- a pile of TypeScript, React, frontend or framework best-practice skills. Those are project-specific and are deliberately absent.
- a shell orchestrator. The loop is interactive, so it can ask you a question when one is needed.

## The flow

```mermaid
flowchart LR
  A[grill-me] --> B[docs/specs/slug.md]
  B --> C{you approve?}
  C -->|no| A
  C -->|yes| D[planning-and-task-breakdown]
  D --> E[tdd or swarm]
  E --> F[code-review]
  F --> G[verify]
  G -->|ACCEPT fails| E
  G -->|ACCEPT passes| H[done]
```

1. **`grill-me`** interviews you in rounds until every branch is resolved, then writes `docs/specs/<slug>.md` with one `ACCEPT:` command.
2. **You approve the spec.** `Status: ready` is the gate.
3. **`planning-and-task-breakdown`** orders the work into small verifiable tasks.
4. **`loop`** builds one task at a time with `tdd`. When tasks are independent and the runtime has subagents, `swarm` fans them out; otherwise it works serially.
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

Seventeen adapted, four original.

| Skill | Use it when | Source |
| --- | --- | --- |
| `loop` | A feature needs the full path from request to verified done | original |
| `verify` | Before saying done, or when asked "does this work?" | original |
| `grill-me` | A request is vague or non-trivial; absorbs `grilling` | mattpocock/skills |
| `domain-modeling` | A term is fuzzy or a decision is hard to reverse | mattpocock/skills |
| `writing-for-agents` | Editing a skill, `AGENTS.md`, or a pointer doc | mattpocock/skills |
| `planning-and-task-breakdown` | A spec needs small ordered tasks | addyosmani/agent-skills |
| `tdd` | Build test-first in vertical slices | mattpocock/skills |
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
| `agent-lab` | A repo needs a hand-built agent loop with a trace | original |

`loop/references/pr.md` is a reference for the PR body, not a skill. `grill-me` absorbs the upstream `grilling` body; `loop` absorbs the spec, build and PR orchestration. Every skill is reachable by its name; there are no generated command files to keep in sync.

## State

Project memory lives under `docs/`; the teaching workspace lives under `learning/`:

```text
docs/
  specs/<slug>.md          the spec and task list
  specs/<slug>.log.md      what the loop did, checked and left for next time
  specs/<slug>.plan.md     the plan, only when the spec is already long
  CONTEXT.md               term, meaning and trap
  decisions.md             append-only decision log
  mistakes.md              agent failures -> gates
  CONSTRAINTS.md           the quality floor `code-review` checks
  feature-map.md           features -> user paths -> evidence
  research/<slug>.md       cited research notes
  security.md              allowlists, approvals, checkpoints, injection
learning/                  generated by teach
  MISSION.md               why this matters, dated
  RESOURCES.md             trusted sources
  lessons/                 one self-contained lesson per file
  learning-records/        what actually stuck
```

Create files lazily: a file appears when there is something to write. The spec and log are the handoff; a fresh session resumes from them. `teach` creates `learning/` when you ask for a topic.

## Gates

One command:

```bash
sh verify.sh
```

It runs `tests/skills-test.sh` (budgets, frontmatter, source lines, README index, reference reachability, rules length) and `eval/selftest.sh` (the eval harness green and red paths).

- `hooks/pre-commit` runs `verify.sh`, or `VERIFY_CMD` when set. Copy it to `.git/hooks/pre-commit` in a repo.
- `eval/cases.jsonl` holds five fresh-session tasks with machine checks. `eval/run.sh` runs them in a temp repo; set `AGENT_CMD`, for example `AGENT_CMD='omp -p' sh eval/run.sh`.
- `docs/CONSTRAINTS.md` is the quality floor `code-review` reads.
- `rules/repo-AGENTS.md` is the per-repo rules template.
- `models.md` is the routing policy and measurement card.

## Context budget

- 21 skills, 17 adapted and 4 original. Fewer descriptions than a full pack.
- A description is 35 words or fewer; a body is 150 lines or fewer.
- Reference material (examples, formats, the agent-lab loop) loads only when its skill points at it.
- Bulk work goes to subagents when available; the main thread keeps summaries, not raw output.
- No always-loaded project rules beyond the optional `rules/global.md` (under 20 lines).
- `tests/skills-test.sh` enforces the count, description words, body lines, README index, reference links and portability tokens.
- Editing the set: `docs/authoring.md` has the frontmatter, budget and portability rules.

## Install

```bash
sh install.sh ~/.omp/agent/skills --rules ~/.omp/agent/RULES.md
sh install.sh --uninstall ~/.omp/agent/skills
sh install.sh --list
```

The script copies `skills/<name>/` folders and puts `NOTICE.md` plus `licenses/` in `<skills-dir>/_attribution/`. `--rules` writes exactly the file you name. No symlinks, no runtime settings, no network. An existing skill folder is left alone unless you pass `--force`.

`npx skills add <owner/repo>` also works, because it reads the same `skills/<name>/SKILL.md` layout. Or copy by hand: `cp -r skills/* <your-skills-dir>/`.

The kit files are used in place: `verify.sh`, `eval/`, `hooks/pre-commit`, `models.md`, `docs/` and `rules/repo-AGENTS.md`.

## Use it

After `install.sh` has copied the skills into your runtime, a repo needs no other setup. State is created under `docs/` when a skill first writes it.

### Start the loop

1. Say **grill me about \<feature\>**, or name `grill-me`. Answer the rounds. It writes `docs/specs/<slug>.md`.
2. Read the spec's `ACCEPT:` line and approve it. `Status: ready` is the only gate `loop` needs.
3. Say **build it**, or name `loop`. It plans, builds one task at a time with `tdd`, reviews with `code-review`, and proves with `verify`. If the context is lost, point the next session at the spec and `docs/specs/<slug>.log.md`; that is the handoff.

Small change? Skip `loop`: name `tdd`, `code-review` or `verify` directly.

### Use one skill at a time

Every skill runs when you name it; its description also lets the runtime auto-invoke it. The table above is the full set. The phrases that route most often:

`grill me about X` -> `grill-me` · `plan this spec` -> `planning-and-task-breakdown` · `build task 2 test-first` -> `tdd` · `review this branch` -> `code-review` · `try to break this diff` -> `interrogate` · `debate redteam @diff` -> `debate` · `does this work?` -> `verify` · `why is this failing?` -> `diagnosing-bugs` · `clean this prose` -> `unslop` · `this keeps happening` -> `retro` · `make verify work in this repo` -> `create-verification-skill` · `build an agent lab` -> `agent-lab`.

For a docs question use `research`; to learn a topic use `teach`; to be drilled use `socratic-tutor`; to pin a term or a decision use `domain-modeling`; to pick a direction use `prototype`; when a fan-out is safe use `swarm`; when a design rule is unclear use `principles`; when editing a skill or `AGENTS.md` use `writing-for-agents`.

## ShipLARP, and working without it

**What I want from ShipLARP:** a repo that starts with a non-interactive build, lint, format and test command named in `AGENTS.md`; a CI gate that runs the same commands; a secrets and destructive-command guard; one deterministic `verify` entry point, so `verify` calls it instead of rediscovering the repo; a feature map or generated verification skill per app; and, later, the issue-tracker bridge for `docs/specs/`. It should not install project-specific stack skills into this set.

**Can this work without it?** Yes, with less enforcement. `verify` names the missing check and proposes the cheapest one; it does not invent a suite. Run `create-verification-skill` once per repo to generate the project-local driver and `docs/feature-map.md`. Put the repo's real commands in `AGENTS.md`. When a mistake repeats, `retro` turns it into a lint, test or CI gate. The gap is that nothing enforces those gates for you, and review plus verification depend on the agent and the human following the process.

## Attribution

Each copied skill starts with a source line naming the upstream repo, commit, license and changes. `NOTICE.md` lists every source; `licenses/` holds the full MIT texts. The pinned commits are in `NOTICE.md`.

## Why these skills

- `grill-me`, `domain-modeling`, `tdd`, `code-review`, `diagnosing-bugs`, `prototype`, `research`, `teach`, `writing-for-agents` from mattpocock/skills: the alignment, vocabulary, test and review disciplines.
- `planning-and-task-breakdown` from addyosmani/agent-skills: small tasks, vertical slices, dependencies.
- `unslop`, `swarm`, `principles`, `interrogate`, `retro`, `create-verification-skill` from pstack: less slop, fearless parallelism, short rules, adversarial review and project-local proof.
- `socratic-tutor` from janestreet/agent_skills: one question at a time, levels 0-5, spaced review.
- Dex Horthy's "12 Rules for a Software Factory That Doesn't Ship Slop" (https://www.youtube.com/watch?v=-NFMsM2y0Vk): expected-pain planning, run the artifact, deterministic anti-slop gates, human review of a stake-dependent subset.
- Cindy Sridharan's testing taxonomy and Lauren Tan's "All Code Is Slop (Except Mine)" (https://www.youtube.com/watch?v=O_zcc6Xl12g): the verification ladder, runtime verification, the feature map, and Chrome DevTools Protocol as the UI evidence path.

## Open questions

- Do `debate redteam` and `interrogate` stay separate, or does one absorb the other?
- Should the eval suite grow past five cases before the first prompt change?
- What is the first measured before/after number for this repo?
- Should `loop` hand off to an issue tracker, or stay local until ShipLARP owns that seam?

What is still missing: [`future.md`](future.md).
