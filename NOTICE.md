# Attribution

This repo contains adapted copies of MIT-licensed skills. Every copied skill starts with a source line naming the upstream repo, commit, license and the changes made. The full upstream license texts are in `licenses/`.

If you redistribute this skill set or a substantial part of it, keep this notice and the licenses.

## mattpocock/skills

- Repo: https://github.com/mattpocock/skills
- Pinned commit: `7dd7987c1ed67ba8703b93955830fc755546ec21`
- License: MIT, Copyright (c) 2026 Matt Pocock
- Adapted skills:
  - `grill-me` from `skills/productivity/grilling` (the `grill-me` alias is merged in)
  - `domain-modeling` from `skills/engineering/domain-modeling`, including `CONTEXT-FORMAT.md` and `DECISIONS-FORMAT.md`
  - `writing-for-agents` from `skills/productivity/writing-for-agents`, including `SKILL-MECHANICS.md`
  - `tdd` from `skills/engineering/tdd`, including `tests.md` and `mocking.md`
  - `code-review` from `skills/engineering/code-review`
  - `diagnosing-bugs` from `skills/engineering/diagnosing-bugs`
  - `prototype` from `skills/engineering/prototype`, including `LOGIC.md` and `UI.md`
  - `research` from `skills/engineering/research`
  - `teach` from `skills/productivity/teach`, including the three format references
  - `principles/references/codebase-design.md` from `skills/engineering/codebase-design`
  - `retro` from `skills/engineering/retro`, merged into the pstack-based `retro`
  - `loop/references/pr.md` from `skills/engineering/pr`
- Upstream `pr` credits Dex Horthy and Humanlayer's `show-me` skill. That credit is kept in the reference.

## addyosmani/agent-skills

- Repo: https://github.com/addyosmani/agent-skills
- Pinned commit: `57d90c8b288b6d87787e6451f24af6e095ef4488`
- License: MIT, Copyright (c) 2025 Addy Osmani
- Adapted skills:
  - `planning-and-task-breakdown` from `skills/planning-and-task-breakdown`
  - `code-review/references/quality-bar.md` from `skills/constraint-driven-development`

## cursor/plugins (pstack)

- Repo: https://github.com/cursor/plugins
- Pinned commit: `67f6abcbeaa4b549c30f7fd7074424b3f747dcab`
- Path: `pstack/`
- License: MIT, Copyright (c) 2026 Lauren Tan
- Adapted skills:
  - `unslop` from `pstack/skills/unslop`
  - `swarm` from `pstack/skills/swarm`
  - `interrogate` from `pstack/skills/interrogate`, including `references/blast-radius.md`
  - `create-verification-skill` from `pstack/skills/create-verification-skill`, including `references/feature-map-example.md`
  - `retro` from `pstack/skills/correct` and `pstack/skills/no-prose`, merged with `mattpocock/skills` `skills/engineering/retro`
  - `in-your-own-words` from `pstack/skills/in-your-own-words`
  - `verify/references/benchmark-checklist.md` from `pstack/skills/benchmark-checklist`
  - `principles` aggregates the 24 principles from `pstack/skills/principle-*` and the README table

## janestreet/agent_skills

- Repo: https://github.com/janestreet/agent_skills
- Pinned commit: `45a7e47ad18b692e0df94df5619bc38b482f3d51`
- License: MIT, Copyright (c) 2026 Jane Street
- Adapted skill:
  - `socratic-tutor` from `socratic-tutor/SKILL.md`

## Ideas, not copied code

- Dex Horthy, "12 Rules for a Software Factory That Doesn't Ship Slop", AI Engineer CODE 2026. https://www.youtube.com/watch?v=-NFMsM2y0Vk. The anti-slop section of `principles`, the expected-pain planning rule in `loop`, and the run-the-artifact rule in `verify` are adapted from the talk.
- Cindy Sridharan's testing taxonomy, as shown in the slide supplied with this repo. `skills/verify/references/verification-ladder.md` uses it as the menu of check types.
- Lauren Tan, "All Code Is Slop (Except Mine)", AI Engineer CODE 2026. https://www.youtube.com/watch?v=O_zcc6Xl12g. The runtime-verification ladder, the feature map and the Chrome DevTools Protocol evidence path in `verify` and `code-review` are adapted from the talk.
- Lauren Tan's mistake-to-check approach (pstack `correct` and `no-prose`, covered in Paul Kuo's article on turning agent mistakes into checks): the inverse pyramid and deterministic-gate ladder live in `retro`, `principles`, and the `workplace` references.
- [t3dotgg/tstack](https://github.com/t3dotgg/tstack) at commit `b4260d887cf22bd26617cdf86847138577d46414` (MIT, Copyright (c) 2026 Theo Browne): the post-PR watching/fix/merge-gate flow in `ship`, old-work takeover/modernization/cleanup in `handoff`, the review-loop budget in `code-review/references/review-loop.md`, and the PR filing/comment attribution rules in `loop/references/pr.md` and `contribute` are independently written summaries of its skill ideas; no upstream code or prose was copied.
- Stephen Toub, "Migrating the GitHub Copilot runtime to Rust, using Copilot", GitHub Blog, 2026-09-16. https://github.blog/ai-and-ml/generative-ai/migrating-the-github-copilot-runtime-to-rust-using-copilot/. The in-place refactor, oracle-protection and orchestration lessons in `workplace` are drawn from this account.
- The loop/review/verify framing also draws on the four repos above.

## Original skills

- `loop`
- `verify`, including `references/verification-ladder.md`
- `debate`
- `split-build`
- `agent-lab`, including `references/loop.py`
- `router`
- `auto-route`
- `bootstrap`, including the vendored `templates/starter/` and `templates/init.sh`
- `workplace`, including `references/` and the starter gates it uses
- `browser-verify`, including `references/scenarios.md` and `references/checklists.md`
- `product-ui`, including references, assets, scripts and flow fixtures, integrated from the user's design-skill draft at https://github.com/KoZsombat/design-skill commit `748f54b392eb904b221cd275814b2ce19f617701` (no upstream license file; first-party source); local edits condense `SKILL.md` to this repo's budget and add `references/checklist.md` and `references/verification.md`
- `contribute`
- `security-review`, including `references/checklist.md` and `references/security_scan.py`
- `ship`, including `scripts/pr_state.py`
- `handoff`

## What changed in the copies

- Removed runtime-specific invocation, model, subagent and issue-tracker fields.
- Replaced issue-tracker output with local `docs/specs/`, `docs/research/` and `learning/` state.
- Removed project-specific stack assumptions (language, framework, component library).
- Kept the method, tightened the prose, and applied this repo's 35-word description and 150-line body budget.
- `create-verification-skill` writes its output into the consuming repo, not into this one.
- Added a serial fallback wherever the original assumed subagents.
