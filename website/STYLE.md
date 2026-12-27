# Style profile

## Product
- What it is, who uses it, device and frequency: **ai-environment**, a portable operating kit for AI coding agents, for developers and small product teams using omp, Claude Code or plain Markdown hosts; desktop and phone landing page, visited once to evaluate and install.
- Primary job (verb + object), and the success signal: **understand the kit and install it**; success is a visitor copying the install command or opening the quickstart.
- Platform and first viewport: single-file HTML/CSS/JS, local SVG assets, dark comfortable mode; the first viewport shows the logo, headline, one-line promise, two actions and the vector field.
- Flow spec (multi-screen only): not applicable for this single landing page.
- Category trust conventions: show the **real gate command** (`sh verify.sh`), **sourced benchmark numbers with limits and date**, and **offline install**. All three are present; no invented social proof.
- Product stance (opinionated defaults we hold, genre lens, saturation gap): evidence first, plain words, quiet craft; data-literate developer tooling rather than an AI marketing page.
- Differentiator / one idea (only fits this subject): one portable loop from a vague request to a verified, evidenced change.
- Visitor 5-second job (see/do): see a coding-agent operating kit with a real loop and proof; install it or read the quickstart.
- Genre (internal lens, quiet/character/atmosphere/data/loud) + what the character/material is: quiet + data; the material is plain Markdown, terminal commands and a measured loop.
- Retention stance (from gate/brief): none — marketing page default; no points, streaks, notifications, community or gamification.
- Retention details (only if the stance is habit/social/combined; otherwise "not applicable"): not applicable.
- Natural return moment (required for habit/social/combined; optional for none): not applicable; one-time evaluation visit.
- Payoff moment (highest-value delivery screen/object, framed as the real artifact) and its peak-end ending: the install command plus quickstart link; one clear next action.

## Stack
- Framework / language: single-file HTML/CSS/JS; no framework runtime or build step.
- Styling system and token format: CSS custom properties derived from `skills/product-ui/scripts/palette.py --main "#1F6FEB"`; one token file in the page's `:root` block.
- Existing components to reuse: `skills/product-ui/assets/tokens.css` token vocabulary and the local `website/logo.svg` mark; no component library.
- Dark/light mechanism: dark default via `data-theme="dark"` with CSS variables; light override via `data-theme="light"` and a keyboard-operable toggle.
- Verify command: `sh tests/landing-page-test.sh && sh verify.sh`; browser proof with `skills/product-ui/scripts/check.mjs` at 1440x900 and 390x844.
- Target devices and font scale: desktop 1440x900 and mobile 390x844; comfortable type scale; system sans with rounded-friendly fallbacks and mono for commands/labels.

## Style source
- Style answer (verbatim adjectives, avoids, likes): "it should look confortable rounded centralized a bit techy, no cards, no ai slop, some artifacts, a generated vector image as the bg like in https://ecc.tools/ also protoflow.ai is quite cool is also lowk cool and clean but no padding https://ploverlabs.ai/ this is also good with the hero and clean layout https://nolana.com/ if u could create the vetor bg images like here it would be amazing meetluminary.ai"
- Derived style values (type voice / shape / surfaces / density / motion / colour use): Manrope-leaning rounded sans and mono labels; large base radius (18px) and generous whitespace; flat near-black field with hairline borders and one deep-blue surface; comfortable centered rhythm; restrained 120-240ms opacity/transform motion; blue main for action and identity, lime accent in the vector field only.
- Visual direction: quiet orbital field, centered stage, rounded typographic artifacts; one repeated mechanism: thin lines that trace the loop from request to evidence.
- Primary reference style (ONE) and the mechanism taken from it: ploverlabs.ai clean centered hero composition; one clear five-second job and no card clutter.
- Other references researched and discarded: ecc.tools (kept the vector-field energy, discarded its density), protoflow.ai (kept clean proof rows, discarded extra sections), nolana.com (kept rounded calm depth, discarded soft glow), meetluminary.ai (kept generated vector-background idea, discarded illustration-heavy layout).
- Loves (verbatim): "a generated vector image as the bg", "hero and clean layout", "comfortable rounded centralized a bit techy".
- Hates (verbatim): "no cards, no ai slop".
- **Rounded comfort vs techy precision** -> rounded geometry with mono command artifacts; dark mode vs light/dark floor -> dark default plus working light override; no cards vs evidence table -> hairline rows and one proof table, no repeated boxed cards; one restrained radial scrim in the vector field keeps orbit lines behind centered copy.

## Composition plan (required before tokens/markup; compose from the brief, never copy an exemplar)
- Hero family (centered launch / centered stage): centered hero because the visitor's five-second job is a single promise and two actions.
- Argument order (real content objects, not a default template): promise -> loop -> kit facts -> benchmark proof with limits -> install CTA -> footer.
- Section rhythm (at least three distinct layouts on a marketing page): centered hero field, numbered hairline steps, full-width ledger proof band, two-column install band, quiet footer.
- Shell decisions (nav, alignment, density, proof device, footer, fold): slim top nav with logo/wordmark and text links plus theme toggle; centered hero and section headings; comfortable density; proof device is a real command + benchmark table; footer carries repo/docs links and MIT note.
- Signature move (unique to this subject): the vector field's orbit lines connect four quiet nodes and resolve into the check mark carried by the new logo; the real install command sits as the primary artifact.
- Content object -> layout (one real quote/value/number/attribute used as a layout element, not only a card): the real `41 skills` and `0.80 / 0.65` token ratios are placed in the ruled proof ledger, not in cards; the install command is the hero artifact.
- Differences from closest exemplar (if 3+ fields matched, change at least two): differs from a standard centered SaaS landing by using a dark vector field, hairline evidence ledger and command artifact rather than feature cards or product screenshots.

## Tokens
- Main colour (user's pick): `#1F6FEB`; dark theme contrast-tuned `--main: #5F95E8`, `--main-hover: #7AA7EC`, `--main-subtle: #14243D`, `--on-main: #0D0E0F`.
- Derived: dark accent `#BDE85F`, accent-on `#0D0E0F`, accent-subtle `#303D14`, tone-light `#C4CCD9`, tone-dark `#082A5D`; light palette keeps `#1A6CEB` main and `#72A00E` accent.
- Colour mode: golden-angle
- Secondary colour role (where the golden-angle accent appears with real area: hero atmosphere/arc, secondary surface band, product/illustration colour, one named emphasis): the lime `--accent` lives in the vector field lines and the logo check, never as a second CTA.
- Type: Manrope / rounded sans with system fallback; ui-monospace for labels, commands and numbers; weights 400/500/600; display sizes 56/40/28 desktop, 40/32/24 mobile; UI sizes 12/14/16/20/24.
- Size preference: comfortable
- Mode: dark (default); light must exist through the override toggle.

## Style lock
| Scale | Values |
| --- | --- |
| Spacing | 0, 4, 8, 12, 16, 24, 32, 48, 64, 96 |
| Type | five UI sizes 12/14/16/20/24; display 40/56/72 desktop and 32/40 mobile; weights 400/500/600 |
| Weights | 400, 500, 600 |
| Radius (max four) | 0, 18px for every rounded surface and control, full circle only for dots |
| Elevation (border vs ring vs shadow) | hairline 1px borders and one subtle ring; no card shadows; one restrained field layer in the SVG |
| Motion (durations, easing, what never animates) | 120-160ms opacity/transform feedback, 200-260ms disclosure; ease-out; reduced-motion instant; never animate layout |

## Overrides of house defaults (each with a reason)
- Centered hero and section headings override the left-aligned default because the user explicitly chose a centered, rounded landing.
- One vector field image carries atmosphere in the first viewport; it is a local procedural SVG, not a decorative CSS gradient.
- No cards: proof and feature content use hairline rows, a ledger table and command artifacts.

## Decisions log
| Decision | Options (recommended marked) | Tradeoffs (UX / risk / cost / technical) | Stakes (decide carefully / clear answer / low-stakes) | Chosen | Why others lost |
| --- | --- | --- | --- | --- | --- |
| Landing surface | single-file HTML + local SVG (recommended) / framework app | single file is offline and verifiable; framework adds runtime/build cost | clear answer | single-file HTML with local SVG assets | no runtime dependency and matches product-ui verified scope |
| Main colour | #1F6FEB (recommended) / #0A5CFF / green | blue matches repo badge and techy trust; green reads more verified but less brand-consistent | clear answer | #1F6FEB | user picked it; dark token keeps contrast |
| Hero composition | centered stage (recommended) / split / editorial | centered is direct but risks emptiness; vector field and ledger hold attention | decide carefully | centered stage with vector field | matches user's reference and five-second job |
| Logo | new rounded square with background (recommended) / keep transparent mark | background gives contrast on dark field and app/social use; loses old teal/orange palette | clear answer | new website/logo.svg, keep docs/assets/logo.svg untouched | user asked for a background |

## Open decisions
- none

## Terms
- skill — a `skills/<name>/SKILL.md` folder with trigger, procedure and output contract.
- loop — the request-to-verified-done path in `skills/loop/SKILL.md`.
- gate — a deterministic command that fails on a real mistake.
- evidence — proof under `docs/evidence/<slug>/` or a command output, never a claim.
- install — `sh install.sh <skills-dir>` without network.

## Voice
- Tone: plain-spoken, evidence-first, restrained, practical.
- Banned words: seamless, supercharge, unleash, elevate, empower, effortless, cutting-edge, next-gen, game-changing, world-class, all-in-one, AI-powered, guaranteed, autonomous, magic, 10x.
- Action names: "Install the kit", "Read the quickstart", "Copy command".

## Real content available
### Real facts (mine the whole source: page, footer, about, metadata, repo docs)
| Fact | Source (page/file) | Where it lands |
| --- | --- | --- |
| 41 plain Markdown skills, 22 adapted from eight MIT packs, 19 original | `README.md` lines 9, 119 | hero trust row and kit rows |
| Real-model adherence 11/11, DeepSeek `deepseek-v4.1-flash`, 2026-12-15 | `README.md` lines 54-56 | proof ledger |
| Benchmark token ratios env/vanilla 0.80 and 0.65; both arms 3/3; 3 replicates per arm; directional, one model | `README.md` lines 54-65 | proof table with limits |
| Install offline with `sh install.sh ~/.omp/agent/skills`; no network install; works with omp, Claude Code or any Markdown skills directory | `README.md` lines 9, 67-74 | install artifact and CTA |
| Done is `sh verify.sh` / ACCEPT plus verify; same gate in hook and CI | `README.md` lines 43, 135-143 | hero proof line and install band |
| Quickstart guide | `docs/QUICKSTART.md` | secondary CTA |
| Open source, MIT | `README.md` / repo license | footer |

- Copy contract: use only the facts above; no invented reviews, statistics or awards. Any missing claim is removed or marked `data-pending`; every stat carries `data-source`.

## Signature move
- The hero vector field traces the request-to-evidence loop and resolves into the logo check; it sits behind the centered copy and never behind body text.

## Real content source quality
- Facts are read from `README.md` and `docs/QUICKSTART.md` on this branch; benchmark limits are copied from the README's own "directional, one model" disclosure. No customer quotes exist; none are fabricated.
