# Product Marketing Context

**Document version:** v2
**Last updated:** 2026-12-28

> Adapted from [coreyhaines31/marketingskills product-marketing](https://github.com/coreyhaines31/marketingskills/blob/52e78c716af775e50b80f72025413872aa0b09b5/skills/product-marketing/SKILL.md), MIT, (c) 2025 Corey Haines. Changes: path moved from `.agents/product-marketing.md` to `docs/product-marketing.md`, compressed to this repo's state convention. The skill reads this file first and can create or update it; never invent quotes, proof or endorsements.

## Product Overview
**One-liner:** A portable operating kit for AI coding agents.
**What it does:** Plain Markdown skills, `docs/` state, deterministic gates, a benchmark and a high-trust workplace path for taking a request to verified done.
**Product category:** AI coding agent operating kit / skill library.
**Product type:** Open-source developer toolkit (Markdown + shell), portable across hosts.
**Business model:** Open source, MIT; no lock-in and no network install.

## Target Audience
**Target companies/people:** Developers and small product teams using AI coding agents (omp, Claude Code, plain Markdown hosts), plus students learning the loop and senior engineers evaluating it.
**Decision-makers:** The developer or tech lead who owns the agent workflow.
**Primary use case:** Turn a vague change request into a spec, build it, review it and prove it.
**Landing page job:** Make developers, students and senior engineers want the repo enough to star it on GitHub in one scroll; show the real kit, loop and proof, then hand them a five-minute first run.
**Jobs to be done:**
- Make agent work predictable without line-by-line diff review.
- Keep project context and decisions in repo files, not chat.
- Prove a change with the project's own checks and the real artifact.

## Positioning
**Competitive alternatives:** Ad-hoc prompting, vendor-specific skill catalogues, larger tool-focused kits. **Status quo:** hand-written tickets and manual review.
**Differentiation:** One small portable set covering the whole request-to-done loop with deterministic checks and recorded evidence.
**Market context:** A portable operating layer for agent-driven software work, not a framework or hosted service. Evaluate against ecc.tools: the repo and site must feel more impressive, carry more explanation, real data and story, and make the star action obvious.
**Why customers choose it:** It works with any Markdown skills host, installs offline, and gates claims with checks instead of prose.
**Visual direction:** Dark-only, comfortable density, neon-lime accent `#D3F064` over a sepia painterly park; one continuous perspective path story (scroll pushes the camera down a receding park path, benches pass on both sides, the kid runs away down the path in perspective, the kite climbs and sways, the star grows in the same sky and the kid jumps to touch it); only the AI-ENVIRONMENT brand section crossfades to a plain horizon lockup with no benches or flowers; no cards, borders, numbered labels, dots or decorative lines. Display type is self-hosted expanded Archivo (SIL OFL). Full brief and tokens live in `website/STYLE.md`.

## Customer Language
**How they describe the problem:**
- "The agent says it is done, but I still have to verify everything."
- "Our context keeps disappearing between sessions."
- "I want the whole loop from idea to proven change, not another prompt pack."
**How they describe the solution:**
- "A portable operating kit for AI coding agents."
- "Done is the ACCEPT command plus verify."
**Words to use:** spec, loop, gate, evidence, verify, portable, plain Markdown.
**Words to avoid:** magic, autonomous, 10x, guaranteed, seamless, framework-specific names.
**Glossary:** skill, reference, spec, change brief, gate, adapted, exemplar.

## Brand Voice
| Attribute | Means | Doesn't mean | Example line |
| --- | --- | --- | --- |
| Plain-spoken | Short sentences, concrete commands and paths | Dumbed down or vague | "Done is the ACCEPT command exiting 0 plus verify." |
| Evidence-first | Claims carry a command, exit code, file:line or number | Cold or robotic | "A green build is not evidence." |
| Restrained | No filler, preamble or hype | Blunt to the point of rudeness | "Write the shortest Markdown that carries the fact." |
| Practical | Reuse existing patterns and the smallest complete diff | Rigid or status-quo worship | "Keep the diff in owned paths." |

**Tone by context:** support and errors are plain steps and ownership; launch notes carry specifics and one number; social keeps the founder's voice within the attributes; legal and billing stay precise.
**Terms we own:** skill, reference, spec, gate, loop, verify, evidence.
**Never use (and why):** "seamless" (the kit names failure modes); "guaranteed" (checks can fail); "autonomous" (a human signs decisions).

## Proof Points
**Metrics:** benchmark results in `README.md` (DeepSeek, n=3 both tasks, acceptance 3/3 both arms, token ratios 0.80 and 0.65); adherence 11/11 in the recorded run.
**Customers:** open-source kit, no named customer logos yet.
**Testimonials:** none recorded; do not invent.
**Value themes:** portable loop, deterministic gates, runtime proof. See `README.md` and `docs/EXEMPLARS.md` for sources and dates.

## Goals
**Business goal:** make request-to-verified-done repeatable across hosts without diff review.
**Conversion action:** star the repo on GitHub (primary); install the kit and run `sh verify.sh` (secondary).
**Current metrics:** see `README.md` results and `TODO.md` for open work. Do not invent star counts, users or testimonials; the recorded proof is the 2026-12-15 README run.

## Learnings

| Date | Learning | Evidence | Applies to | Status |
| --- | --- | --- | --- | --- |
| 2026-12-27 | Short, plain rules make skills followable across hosts. | `rules/global.md` uses the same shape in every skill. | voice, docs | active |

## Changelog

- v4 (2026-12-28) — Movement rebuilt as a perspective path run: camera pushes down the path, benches pass as 3D actors, kid shrinks down the path and jumps to the star, foreground parallax, plain brand horizon; no section image swaps.
- v3 (2026-12-28) — Direction refined after user review: neon-lime accent replaces blue, continuous story replaces section image swaps, star lives in the story, real park benches/parallax/scroll-only runner, expanded Archivo display type and split-kite mark.
- v2 (2026-12-28) — Landing page brief added: audience, GitHub-star conversion goal, competitor framing, `#228CF5` dark-only visual direction and the no-card/editorial constraints from the product-ui gate.
- v1 (2026-12-27) — Initial context captured from `README.md`, `AGENTS.md` and `rules/global.md`; confirm customer wording before using it in public copy.
