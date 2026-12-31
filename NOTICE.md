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

## blader/humanizer

- Repo: https://github.com/blader/humanizer
- Pinned commit: `a32f24407364c74c812b43c15926d638bee1e072`
- License: MIT, Copyright (c) 2025 Siqi Chen
- Adapted skill:
  - `humanizer` from `SKILL.md`, including `references/patterns.md`

## DietrichGebert/ponytail

- Repo: https://github.com/DietrichGebert/ponytail
- Pinned commit: `ebd8654c2c627f721eb8f9c0d1bd4090a29f9e10`
- License: MIT, Copyright (c) 2026 DietrichGebert
- Adapted skill:
  - `ponytail` from `SKILL.md`

## coreyhaines31/marketingskills

- Repo: https://github.com/coreyhaines31/marketingskills
- Pinned commit: `52e78c716af775e50b80f72025413872aa0b09b5`
- License: MIT, Copyright (c) 2025 Corey Haines
- Adapted skill:
  - `marketing-council` from the 32 app-relevant skills (`product-marketing`, `customer-research`, `marketing-psychology`, `offers`, `pricing`, `competitors`, `launch`, `marketing-plan`, `marketing-ideas`, `copywriting`, `copy-editing`, `cro`, `signup`, `onboarding`, `popups`, `paywalls`, `emails`, `social`, `content-strategy`, `referrals`, `lead-magnets`, `free-tools`, `churn-prevention`, `seo-audit`, `ai-seo`, `schema`, `site-architecture`, `programmatic-seo`, `analytics`, `conversion-tracking`, `ab-testing`, `attribution`), including the compressed `marketing-council` advisor bench in `references/council.md`; `docs/product-marketing.md` from `skills/product-marketing`, compressed into grouped references in `references/`

## latent-spaces/brag

- Repo: https://github.com/latent-spaces/brag
- Pinned commit: `51a7c5adb8d8dbd766882b12aa35dd167dfa358f`
- License: MIT, Copyright (c) 2026 Shunit Haviv Hakimi
- Vendored skill:
  - `brag` from `skills/brag`, including `SKILL.md`, `slim.md`, `references/`, `scripts/`, and `assets/` (music, SFX and cue metadata). Local changes: compressed `SKILL.md` to this repo's description/body budgets, runtime-neutral skill path wording, invocation-time `scripts/check-tools.sh`, `assets/MANIFEST.md` for raw asset reachability, visual-world theme adoption, the pre-build question contract and `scripts/check-theme.sh`. Upstream media binaries are unmodified.
- Bundled media, not covered by the MIT license above:
  - Music: "Happy Beats / Business Moves" (Vol. 1, 9, 10, 11, 12) by Sascha Ende (https://ende.app/en), licensed under CC BY 4.0. Credit: `Music: Sascha Ende, ende.app (CC BY 4.0)`. Full terms and track list in `skills/brag/assets/music/README.md`.
  - SFX: CC0 public domain sound effects from Kenney (https://kenney.nl/), recorded in `skills/brag/references/audio.md` and catalogued in `skills/brag/assets/sfx/sfx-analysis.md`.

## Ideas, not copied code

- Dex Horthy, "12 Rules for a Software Factory That Doesn't Ship Slop", AI Engineer CODE 2026. https://www.youtube.com/watch?v=-NFMsM2y0Vk. The anti-slop section of `principles`, the expected-pain planning rule in `loop`, and the run-the-artifact rule in `verify` are adapted from the talk.
- Cindy Sridharan's testing taxonomy, as shown in the slide supplied with this repo. `skills/verify/references/verification-ladder.md` uses it as the menu of check types.
- Lauren Tan, "All Code Is Slop (Except Mine)", AI Engineer CODE 2026. https://www.youtube.com/watch?v=O_zcc6Xl12g. The runtime-verification ladder, the feature map and the Chrome DevTools Protocol evidence path in `verify` and `code-review` are adapted from the talk.
- Lauren Tan's mistake-to-check approach (pstack `correct` and `no-prose`, covered in Paul Kuo's article on turning agent mistakes into checks): the inverse pyramid and deterministic-gate ladder live in `retro`, `principles`, and the `workplace` references.
- [t3dotgg/tstack](https://github.com/t3dotgg/tstack) at commit `b4260d887cf22bd26617cdf86847138577d46414` (MIT, Copyright (c) 2026 Theo Browne): the post-PR watching/fix/merge-gate flow in `ship`, old-work takeover/modernization/cleanup in `handoff`, the review-loop budget in `code-review/references/review-loop.md`, and the PR filing/comment attribution rules in `loop/references/pr.md` and `contribute` are independently written summaries of its skill ideas; no upstream code or prose was copied.
- Stephen Toub, "Migrating the GitHub Copilot runtime to Rust, using Copilot", GitHub Blog, 2026-09-16. https://github.blog/ai-and-ml/generative-ai/migrating-the-github-copilot-runtime-to-rust-using-copilot/. The in-place refactor, oracle-protection and orchestration lessons in `workplace` are drawn from this account.
- The loop/review/verify framing also draws on the four repos above.
- Elite Developer Knowledge, Instagram post criterion (find useless LLM-added code patterns, research examples, search the codebase, use read-only subagents, report slop types with locations and deletion estimates, ask for the list before deleting), https://www.instagram.com/p/DhWapb7uyuK/, 2026-12-24, retrieved 2026-12-27. The `slop-audit` procedure and its criteria reference are original text drawn from this idea; no caption text or code was copied.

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
- `product-ui`, including references (direction, systems, craft, slop, research, workflow, art, fonts, motion, critique, surfaces, production, design-system), assets and scripts, integrated from the user's design-skill draft at https://github.com/KoZsombat/design-skill commit `e9380690d872bea8511340291fef069245dcd00b` (no upstream license file; first-party source); local edits keep `SKILL.md` within this repo's budget, use a prototype-only workflow that hands approved designs to the loop, split unwaivable floor checks from opt-in style-profile taste warnings, add brief-driven tools and an asset-manifest checker, restore principles-only audit/runtime/design-system modules (`inspect_styles.py`, `shot.py`, `design_system.py`, `surfaces.md`, `production.md`, `design-system.md`), and omit upstream exemplar galleries, style-specific pixel/wind assets and repo-bound QA runners/tests
- `contribute`
- `security-review`, including `references/checklist.md` and `references/security_scan.py`
- `audit`, including `references/security.md`, `references/performance.md`, `references/accessibility.md` and `references/data-dependencies.md`
- `ship`, including `scripts/pr_state.py`
- `handoff`
- `routines`, including seven references under `references/`
- `council`
- `slop-audit`, including `references/criteria.md`, original audit procedure and criteria summary drawn from the idea credit above

## What changed in the copies

- Removed runtime-specific invocation, model, subagent and issue-tracker fields.
- Replaced issue-tracker output with local `docs/specs/`, `docs/research/` and `learning/` state.
- Removed project-specific stack assumptions (language, framework, component library).
- Kept the method, tightened the prose, and applied this repo's 35-word description and 150-line body budget.
- `create-verification-skill` writes its output into the consuming repo, not into this one.
- Added a serial fallback wherever the original assumed subagents.
