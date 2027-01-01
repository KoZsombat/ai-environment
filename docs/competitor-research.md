# Competitor research and gap scope — 2026-12-28

Quick scan using the marketing-council competitor-profiling discipline. Sources: official GitHub READMEs and GitHub repository metadata fetched 2026-12-28, pinned to the commits below. Depth: quick scan. No Firecrawl or DataForSEO, no review mining, no traffic estimates. "Not observed" is not "absent"; facts, inference and implications stay separate. Re-run when a competitor ships a structural change.

## Our product in one line

Portable operating kit for AI coding agents: plain Markdown skills, `docs/` state, deterministic gate, runtime verification, benchmark and `workplace` plan. Distribution: clone the repo, then `sh install.sh <skills-dir>`; omp is verified, Claude Code is partial, other Markdown hosts are unverified for role routing.

## Competitor snapshot

| Project (README commit) | Stars / forks (2026-12-28) | Licence | Observed shape |
| --- | --- | --- | --- |
| [Superpowers](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195) | 345,024 / 30,577 | MIT | Composable software-development methodology; auto-triggering skills; spec in chunks before code; subagent-driven development; per-harness install sections and marketplaces |
| [BMad Method](https://github.com/bmad-code-org/BMAD-METHOD/tree/2047f07bc848a1f92fa28790237092cf3d260427) | 57,475 / 6,299 | MIT | One `bmad` Chief of Staff; Facilitation Engine with zero skill-bloat claim; Fast Lane for small changes, Full Depth for larger work; existing codebases; `_bmad/custom/`; modules via `npx` and plugin marketplaces; Toolsmith includes `bmad-eval`; BMad Loop CLI/TUI orchestrator |
| [Spec Kit](https://github.com/github/spec-kit/tree/571736d35db0f0611f2faf90bc0703f2eb632670) | 157,394 / 14,110 | MIT | Spec-driven development plus separate bug-fixing and idea-assessment processes; constitution once per project; extensions, hooks, presets, workflows, bundles, private catalogs and offline/air-gapped local sources |
| [OpenSpec](https://github.com/Fission-AI/OpenSpec/tree/304d005d68563cf024f029aa65efb3d788fa3a10) | 77,993 / 5,322 | MIT | Built for brownfield, not only greenfield; explore -> propose change folder -> apply -> archive updates specs; delta requirements such as `## ADDED Requirements`; advertised 30+ tools; npm/Homebrew/install script; Stores beta for cross-repo specs |
| [Addy Osmani agent-skills](https://github.com/addyosmani/agent-skills/tree/702dac3bb2282d8c88c003acb15070e21331cd08) | 127,177 / 13,234 | MIT | 26 skills, 10 slash commands across define/plan/build/verify/review/ship; automatic skill activation; `/build auto` one approved pass; `npx skills add` advertised for 70+ agents; plugin marketplaces; `/constraints`, `/webperf`, `/a11y`, `/code-simplify` |
| [ECC](https://github.com/affaan-m/ECC/tree/5c589b6968c23a3abbf4f08b83d0cfba54ec8bb0) | 330,992 / 48,186 | MIT | 72 agents, 329 skills, 99 command shims; hooks, rules, memory, continuous learning and AgentShield scanning; guided multi-harness installer with preflight, install-state ownership, `doctor`, `repair` and uninstall; GitHub App Pro tier for private repos from $19/seat/mo |
| [Task Master](https://github.com/eyaltoledano/claude-task-master/tree/c0c98d367c55296bfe69e65680625b6db437af02) | 28,674 / 2,646 | MIT + Commons Clause | MCP server and CLI task graph; PRD parsing, dependencies, `next`, research and selective 36-tool loading; requires model-provider API keys |
| **ai-environment** | 0 / 0 | MIT | 41 skills, local docs state, single `verify.sh` gate, runtime surface contract, benchmark v2, pre/post `council`, scale-capped `audit`, `workplace`; clone + `install.sh` distribution |

## Gaps that matter at our scale

### 1. Install lifecycle and discoverability (new gap)
- **Observed:** ECC ships a guided installer with preflight, install-state ownership, `doctor`, `repair` and uninstall. Addy advertises `npx skills add` across 70+ agents and plugin marketplaces; BMad and OpenSpec also ship `npx`/plugin install paths and 30+ tool integrations. Superpowers installs through official and project marketplaces per harness.
- **Ours:** `install.sh` copies plain folders, skips changed files unless `--force`, has `--list` and `--uninstall`, and has no manifest of owned files, hash drift, `doctor` or `repair`. No skills-CLI or plugin-marketplace listing is observed.
- **Inference:** adoption friction and update safety are the largest practical gaps, not the core loop or verification model.
- **Implication:** add an install manifest with ownership, non-destructive updates, `doctor` and `repair`, keep `install.sh` zero-network as the fallback, and expose a listing path without runtime lock-in. Mapped to TODO "Install lifecycle and discoverability".

### 2. Brownfield delta specs (new gap)
- **Observed:** OpenSpec is explicitly built for brownfield and records change folders with delta requirements that archive into updated specs. BMad supports existing codebases with a fast lane for small changes. Spec Kit has a constitution once per project and separate bug-fixing and idea-assessment entry points. Spec Kit capabilities include presets, extensions and private catalogs.
- **Ours:** each change uses a local spec deleted after explicit good; the PR body is the resume. There is no explicit added/modified/removed delta against existing behaviour and no optional system baseline. `workplace` reads the repo and stops at a plan.
- **Inference:** our primary path is feature addition in existing repos, so an explicit delta record matters; a persistent `openspec/` folder would conflict with our local-only spec decision.
- **Implication:** add a delta section (`Added`/`Modified`/`Removed` behaviour) to the spec and PR body, and adoption notes in `workplace`; keep persistent baseline opt-in only. Mapped to TODO "Brownfield delta specs".

### 3. Skill behaviour evaluation (existing gap, sharpen it)
- **Observed:** BMad Toolsmith includes `bmad-eval` to measure whether skills work; Superpowers' `writing-skills` includes a testing methodology.
- **Ours:** `dev/eval/` covers routing, adherence and benchmark cases; per-skill behaviour under pressure and record/regrade are not observed.
- **Inference:** routing coverage is not enough to prove a skill changes behaviour when it matters.
- **Implication:** add on-demand pressure fixtures and record/regrade cases to existing `dev/eval/` rather than a second harness. Mapped to TODO "Engineering checklists and skill behaviour evals".

### 4. Host matrix, task execution and orchestration (existing gap, confirm scope)
- **Observed:** Superpowers, OpenSpec and Addy advertise broad harness support and install paths; BMad ships a deterministic loop orchestrator and TUI; Superpowers describes subagent-driven development; Task Master persists tasks with dependencies, PRD parsing and `next` over MCP/CLI.
- **Ours:** task dependencies already exist in `planning-and-task-breakdown`, and `docs/program.md` has wave and path-overlap checks through `program-check.sh`. The host matrix verifies omp; Claude Code is partial; other hosts are unverified. There is no executable queue or `next` command.
- **Inference:** the plan format is not the gap; host verification and executable orchestration are. A hosted MCP task service would violate zero-network and no-runtime-lock-in constraints.
- **Implication:** verify the Claude Code and unknown-host matrix first; keep the executable orchestrator conditional on real multi-session pain. Mapped to TODO "Host matrix..." and "Executable orchestrator...".

### 5. Skill context cost (existing priority, validated)
- **Observed:** BMad markets zero skill bloat and adaptive coaching instead of flooding context; ECC ships 329 skills, which is also a cautionary scale example.
- **Ours:** 41 skill descriptions use 1,695 of the 1,700-word always-loaded cap.
- **Inference:** pruning and merging beats adding more skills, even when competitors advertise larger catalogues.
- **Implication:** keep "Cut always-loaded skill context" first; do not copy 300+ skill catalogues or 72 named agents.

## Where we already lead or hold parity

- **Portable state, no lock-in:** plain Markdown skills plus `docs/` state; zero-network install; no MCP server, API key or hosted dependency required. Spec Kit and OpenSpec also emphasize portable files; Task Master and ECC lean toward runtime or hosted layers.
- **Verification and trust:** one deterministic `verify.sh`, `ACCEPT:` command, runtime surface contract across CLI/API/browser, cross-family `split-build`, pre/post `council`, scale-capped `audit`, and committed proof evidence. Comparable benchmark numbers were not observed in the scanned READMEs; do not claim absence without a wider check.
- **Focused catalogue:** 41 skills with a budget and a test each; product-ui integrates rendered screenshot, contrast and accessibility evidence in one workflow; Addy lists separate `/webperf` and `/a11y` commands.
- **Delivery and loop controls:** `ship` and `handoff` cover PR watching and old-work takeover; `loop` records cost, resume state, decisions and cleanup consent. Superpowers and BMad have strong planning/orchestration stories, but no observed equivalent to our cleanup-consent and evidence-commit contract.
- **Greenfield and existing repos:** `workplace` plans any repo without scaffolding; `bootstrap` covers the empty-dir starter. The missed piece is the explicit brownfield delta above, not the absence of a workflow.

## Rejected or not now (with reasons)

- **300+ skills / 72 agents / persona menus:** conflicts with the context-cost priority and our one-job-per-skill rule. ECC is evidence that size is a cost, not a target.
- **External MCP task service and provider API keys (Task Master):** violates zero-network install and no-runtime lock-in. Keep the local task graph and add an executable queue only if multi-session pain is measured.
- **Slash-command surface:** this kit intentionally uses plain-language routing (`auto-route`/`router`); slash-command menu parity is not worth a second invocation model.
- **Hosted Pro tier, GitHub App and payment funnel (ECC):** out of scope for a free MIT operating kit; do not copy the funnel before demand exists.
- **20-language READMEs, Discord, star-history badges and a separate docs site:** marketing polish not proven to drive the current goal. Keep the landing page, install path and OSS launch trials first.
- **Enterprise private catalogs, workflow overlays and cross-repo Stores:** team-scale features; revisit only after adoption signals. OpenSpec Stores is beta; Spec Kit catalogs target private/team setups.
- **Separate idea-assessment or bug-fix skills:** Spec Kit's separate processes are useful evidence for entry-point clarity, but our `grill-me`, `research`, `prototype` and `diagnosing-bugs` already cover those jobs; extend existing skills instead of adding another.
- **Persistent `openspec/`-style state by default:** conflicts with the chosen local-only spec/log workflow; use PR-body deltas and opt-in baseline only.

## Limits

- Not checked: hands-on installs of any competitor, review-site mining, search-traffic estimates, user interviews or comparative quality tests.
- README claims and GitHub metadata are dated snapshots; star counts are not product quality.
- No raw profile folders were committed; sources are the pinned official READMEs and GitHub API metadata above.
