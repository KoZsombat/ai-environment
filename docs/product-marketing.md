# Product Marketing Context

**Document version:** v2
**Last updated:** 2026-12-27

> Adapted from [coreyhaines31/marketingskills product-marketing](https://github.com/coreyhaines31/marketingskills/blob/52e78c716af775e50b80f72025413872aa0b09b5/skills/product-marketing/SKILL.md), MIT, (c) 2025 Corey Haines. Changes: path moved from `.agents/product-marketing.md` to `docs/product-marketing.md`, compressed to this repo's state convention. The skill reads this file first and can create or update it; never invent quotes, proof or endorsements.

## Product Overview
**One-liner:** A portable operating kit for AI coding agents.
**What it does:** Plain Markdown skills, `docs/` state, deterministic gates, a benchmark and a high-trust workplace path for taking a request to verified done.
**Product category:** AI coding agent operating kit / skill library.
**Product type:** Open-source developer toolkit (Markdown + shell), portable across hosts.
**Business model:** Open source, MIT; no lock-in and no network install.

## Target Audience
**Target companies/people:** Developers and small product teams using AI coding agents (omp, Claude Code, plain Markdown hosts).
**Decision-makers:** The developer or tech lead who owns the agent workflow.
**Primary use case:** Turn a vague change request into a spec, build it, review it and prove it.
**Jobs to be done:**
- Make agent work predictable without line-by-line diff review.
- Keep project context and decisions in repo files, not chat.
- Prove a change with the project's own checks and the real artifact.

## Positioning
**Competitive alternatives:** Ad-hoc prompting, vendor-specific skill catalogues, larger tool-focused kits. **Status quo:** hand-written tickets and manual review.
**Differentiation:** One small portable set covering the whole request-to-done loop with deterministic checks and recorded evidence.
**Market context:** A portable operating layer for agent-driven software work, not a framework or hosted service.
**Why customers choose it:** It works with any Markdown skills host, installs offline, and gates claims with checks instead of prose.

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
**Conversion action:** primary goal is **starring the GitHub repository** (`https://github.com/KoZsombat/ai-environment`); install the kit and run `sh verify.sh` is the quiet secondary next step.
**Landing page:** single-file `website/index.html`, dark-only (no light toggle), hero-only colour field + restrained dark/neutral sections, sticky glass header, animated hero/orbits/reveals, new `website/logo.svg` loop-burst mark in header/footer only, local vector backdrop, hero primary CTA "Star on GitHub", full 41-skill searchable catalog and embedded three-run quickstart; no raw Markdown download links; copy uses the documented proof points only.
**Current metrics:** see `README.md` results and `TODO.md` for open work.

## Learnings

| Date | Learning | Evidence | Applies to | Status |
| --- | --- | --- | --- | --- |
| 2026-12-27 | Short, plain rules make skills followable across hosts. | `rules/global.md` uses the same shape in every skill. | voice, docs | active |

## Changelog

- v4 (2026-12-28) — User clarified the site goal is GitHub stars: hero primary CTA is "Star on GitHub", install/quickstart secondary; `Conversion goal:` is required by the style gate; dark-only and restrained section colour are recorded.
- v3 (2026-12-28) — Revision 2 landing feedback: colour bands, sticky header, motion/still, logo placement, in-page quickstart and 41-skill catalog, no Markdown downloads; skill gains Figma/motion/brand/in-page gates.
- v2 (2026-12-27) — Added public landing page direction and conversion path from the approved landing-page brief; facts remain sourced from `README.md` and `docs/QUICKSTART.md`.
- v1 (2026-12-27) — Initial context captured from `README.md`, `AGENTS.md` and `rules/global.md`; confirm customer wording before using it in public copy.
