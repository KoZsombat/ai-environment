# Style profile

## Product
- What it is, who uses it, device and frequency: **ai-environment**, a portable operating kit for AI coding agents, for developers and small product teams using omp, Claude Code or plain Markdown hosts; desktop and phone landing page, visited once to evaluate and install.
- Primary job (verb + object), and the success signal: **understand the kit and install it**; success is a visitor copying the install command, reading the in-page quickstart or opening the full 41-skill catalog.
- Platform and first viewport: single-file HTML/CSS/JS, local SVG assets, dark default with light override; sticky header, then a dark vivid hero with the large "real loop" lime highlight, one primary action, one quiet in-page quickstart link and sourced facts.
- Flow spec (multi-screen only): not applicable for this single landing page.
- Category trust conventions: show the **real gate command** (`sh verify.sh`), **sourced benchmark numbers with limits and date**, **offline install and full quickstart in the page**, and the **full skill catalog**; no invented social proof and no raw Markdown download links.
- Product stance (opinionated defaults we hold, genre lens, saturation gap): evidence first, plain words, expressive craft; a colourful developer-tool editorial field rather than a quiet monochrome wireframe or AI marketing page.
- Differentiator / one idea (only fits this subject): one portable loop from a vague request to a verified, evidenced change, now with the whole kit visible in-page.
- Visitor 5-second job (see/do): see a coding-agent operating kit with a real loop, colour and proof; install it or jump to the quickstart.
- Genre (internal lens, quiet/character/atmosphere/data/loud) + what the character/material is: bold + data; the material is plain Markdown, terminal commands, a measured loop and 41 real skills.
- Retention stance (from gate/brief): none — marketing page default; no points, streaks, notifications, community or gamification.
- Retention details (only if the stance is habit/social/combined; otherwise "not applicable"): not applicable.
- Natural return moment (required for habit/social/combined; optional for none): not applicable; one-time evaluation visit.
- Payoff moment (highest-value delivery screen/object, framed as the real artifact) and its peak-end ending: the install command plus the in-page three-run quickstart; one clear next action.
- Figma source (file/frame URL and connected tool, or "unavailable — design board used"): unavailable — design board used; `scripts/figma_handoff.py` and `references/figma.md` added to the skill for future handoffs.

## Stack
- Framework / language: single-file HTML/CSS/JS; no framework runtime or build step.
- Styling system and token format: CSS custom properties derived from `skills/product-ui/scripts/palette.py --main "#1F6FEB"` plus documented band/spark tokens in the page's `:root` blocks (dark default, light override).
- Existing components to reuse: `skills/product-ui/assets/tokens.css` token vocabulary and the local `website/logo.svg` mark; no component library.
- Dark/light mechanism: dark default via `data-theme="dark"` with CSS variables; light override via `data-theme="light"` and a keyboard-operable toggle; hero and colour bands stay committed fields, base surfaces switch.
- Verify command: `sh tests/landing-page-test.sh && sh verify.sh`; browser proof with `skills/product-ui/scripts/check.mjs` at 1440x900 and 390x844.
- Target devices and font scale: desktop 1440x900 and mobile 390x844; comfortable type scale; rounded display with system fallback and mono for commands/labels/data.
- Figma source: unavailable — design board used (Figma phase added to `product-ui`, no Figma connection in this host).

## Style source
- Style answer (verbatim adjectives, avoids, likes): "it should look confortable rounded centralized a bit techy, no cards, no ai slop, some artifacts, a generated vector image as the bg like in https://ecc.tools/ also protoflow.ai is quite cool is also lowk cool and clean but no padding https://ploverlabs.ai/ this is also good with the hero and clean layout https://nolana.com/ if u could create the vetor bg images like here it would be amazing meetluminary.ai"; revised review: "no anims, no figma phase, the logo is ass, header isnt sticky, some paddings are off… the whole thing is boring it should have more personality and color in it"; "no md downloading every data should be in the site"; "logo should only be shown in the header and maybe in the footer but not in the hero again".
- Derived style values (type voice / shape / surfaces / density / motion / colour use): rounded display (`SF Pro Rounded`/`Avenir Next` fallback) and mono labels; 12/18/24px radii with circles only for dots/step numbers; flat saturated colour bands (lime loop, warm proof, cobalt install); comfortable centered rhythm; purposeful entrance + slow orbit + scroll reveal; cobalt/lime/coral colour with ink contrast.
- Visual direction: "Loop Lab": lime highlight on ink, moving orbital rings over a vivid cobalt/lime/coral vector field, full-width colour bands; one repeated mechanism: a loop that moves from request to evidence and resolves into the mark.
- Primary reference style (ONE) and the mechanism taken from it: upstream design-skill `ai-environment` preview (in-page skill catalog, source-backed proof, copy artifact, warm/cool colour fields); finish calibrated against `style-consumer-soft` and `style-glass-depth`, without copying layouts or assets.
- Other references researched and discarded: ecc.tools (kept vector-field energy, discarded density), protoflow.ai (kept clean proof rows, discarded extra sections), nolana.com (kept rounded calm depth, discarded soft glow), meetluminary.ai (kept generated vector-background idea, discarded illustration-heavy layout).
- Loves (verbatim): "a generated vector image as the bg", "hero and clean layout", "comfortable rounded centralized a bit techy"; better previews `consumer-soft`, `glass-depth`, `ai-environment`, `nutrition-app`.
- Hates (verbatim): "no cards", "no ai slop", "boring".
- Conflicts and which side won: user wants more colour/personality than the quiet monochrome default; bold band tokens and lime highlight override the house quiet default, while contrast, reduced motion and real facts stay floor rules; no cards -> hairline rows/table/catalog, no card grid.

## Composition plan (required before tokens/markup; compose from the brief, never copy an exemplar)
- Hero family (centered launch / centered stage) and why: centered stage because the visitor's five-second job is one promise and two actions; a vivid vector field and moving orbit rings replace the previous empty monochrome hero.
- Argument order (real content objects, not a default template): sticky header -> hero promise + lime highlight -> lime loop band (5 stages) -> dark kit band (41 skills catalog with search/filter) -> warm proof band (sourced ledger) -> cobalt install band (command artifact) -> in-page quickstart -> quiet footer.
- Section rhythm (at least three distinct layouts on a marketing page): centered hero field, lime full-bleed numbered loop rows, two-column kit + two-column skill catalog, warm split proof ledger, cobalt install artifact, three-column quickstart steps with two-column extras.
- Shell decisions (nav, alignment, density, proof device, footer, fold): sticky glass header in normal flow with logo/wordmark, 4 links + theme toggle (links hidden on small mobile), right space; comfortable density; proof device is a real install command + dated benchmark table; footer carries in-page quickstart, kit anchor and GitHub link; no raw `.md` links.
- Signature move (unique to this subject): the lime-blocked "real loop" headline over slowly orbiting orbit rings that tie the hero field to the logo's loop arrow, then the colour cases carry the loop (lime), proof (warm) and install (cobalt).
- Content object -> layout (one real quote/value/number/attribute used as a layout element, not only a card): the **41-skill catalog** with live search/filter and the **0.80 / 0.65** token ratios in the ruled proof ledger are layout objects; the install command is the hero-independent artifact.
- Differences from closest exemplar (if 3+ fields matched, change at least two): differs from upstream ai-environment by a centered single-CTA hero, lime/coral/cobalt colour bands, a 41-skill searchable ruled catalog and an embedded quickstart instead of a multi-tab demo board.

## Tokens
- Main colour (user's pick): `#1F6FEB`; dark theme contrast-tuned `--main: #5F95E8`, `--main-hover: #86B3F4`, `--main-subtle: #142846`, `--on-main: #081120`.
- Derived: dark accent `#C8F560` (palette golden-angle `#BDE85F` tuned to lime), accent-hover `#D9FB86`, accent-on `#0B1014`, accent-subtle `#2F3D16`; light accent `#72A00E`, accent-on `#151719`; tone-light `#C4CCD9`, tone-dark `#082A5D`; light main `#1A6CEB`.
- Colour mode: golden-angle
- Secondary colour role (where the golden-angle accent appears with real area: hero atmosphere/arc, secondary surface band, product/illustration colour, one named emphasis): lime accent fills the **loop band**, the **real loop** highlight and the logo background; warm spark `#FF855A` (from the original orange mark) fills the **proof band**, orbit node and active icon accents; cobalt tone fills the **install band** and hero bloom; all text/background pairs contrast-checked.
- Brand mark (concept, background, colour roles, checker/proof path): "Loop burst": lime squircle background, ink loop arrow, cobalt core, coral 8-point spark; `website/logo.svg`; `python3 skills/product-ui/scripts/brand_check.py website/logo.svg` -> OK (7 shapes, 3 chromatic colours, background present).
- Type: rounded display family + clean sans fallback; mono for labels, commands, numbers; weights 400/500/600; display sizes clamp 34-94; UI 12/13/14/15/16/17/21/24.
- Size preference: comfortable
- Mode: dark (default); light override via toggle.

## Style lock
| Scale | Values |
| --- | --- |
| Spacing | 0, 4, 8, 12, 16, 24, 32, 48, 64, 72, 96, 120 (section padding clamp 72-120; equal top/bottom) |
| Type | 12/13/14/15/16/17/21/24 UI and command; display 34/42/54/94 clamp; weights 400/500/600 |
| Weights | 400, 500, 600 |
| Radius (max four) | 0, 18px base for every rounded surface/control/chip; full circle only for dots/step numbers |
| Elevation (border vs ring vs shadow) | 1px hairlines; sticky header shadow only after scroll; no card shadows; one SVG vector field layer |
| Motion (durations, easing, what never animates) | hero rise 640ms stagger 60-80ms, scroll reveal 620ms, orbit loops 46s/68s, hover 140ms, press 100ms; ease-out `cubic-bezier(.2,.7,.2,1)`; reduced-motion static; never animate layout or use transition:all |

## Overrides of house defaults (each with a reason)
- Centered hero and section headings override the left-aligned default because the user chose a centered, rounded landing.
- Full-width lime, warm and cobalt bands override quiet neutral surfaces because the user reported the first page as boring and asked for more personality/colour; contrast and one-system rules remain.
- Sticky glass header with `data-stuck` border/shadow and a small mobile header overrides a static nav because the user requires a sticky header.
- In-page quickstart and 41-skill catalog override raw Markdown download links because the user requires all data in the page.
- Logo appears in the sticky header and footer only (not repeated in the hero); hero art starts below the in-flow header with generous padding.

## Decisions log
| Decision | Options (recommended marked) | Tradeoffs (UX / risk / cost / technical) | Stakes (decide carefully / clear answer / low-stakes) | Chosen | Why others lost |
| --- | --- | --- | --- | --- | --- |
| Landing surface | single-file HTML + local SVG (recommended) / framework app | single file is offline and verifiable; framework adds runtime/build cost | clear answer | single-file HTML with local SVG assets | no runtime dependency and matches product-ui verified scope |
| Main colour | #1F6FEB (recommended) / #0A5CFF / green | blue matches repo badge and techy trust; green reads more verified but less brand-consistent | clear answer | #1F6FEB | user picked it; dark token keeps contrast |
| Hero composition | centered stage with colour field (recommended) / split / editorial | centered is direct; vivid field, highlight and orbit rings add personality | decide carefully | centered stage + lime highlight + orbit rings | matches user's reference and five-second job, fixes boring review |
| Logo | lime squircle with ink loop, cobalt core and coral spark (recommended) / blue square check | colour and silhouette carry identity; must stay legible at 16px | clear answer | `website/logo.svg` loop burst, header + footer only | first blue-square check was rejected as generic |
| Data surface | in-page quickstart + searchable 41-skill catalog (recommended) / link README/QUICKSTART files | in-page duplicates some copy in one file but avoids downloads and gives the full product view | clear answer | all facts and quickstart embedded; no `.md` href | user requires no Markdown downloads |
| Motion | hero rise + slow orbit + scroll reveal (recommended) / static / many micro-animations | one signature stays readable; slow loops need reduced-motion branch | clear answer | hero rise, 2 orbit rings, reveals, sticky state, copy feedback | fixes no-anims review without turning into motion noise |

## Open decisions
- none

## Terms
- skill — a `skills/<name>/SKILL.md` folder with trigger, procedure and output contract.
- loop — the request-to-verified-done path in `skills/loop/SKILL.md`.
- gate — a deterministic command that fails on a real mistake.
- evidence — proof under `docs/evidence/<slug>/` or a command output, never a claim.
- install — `sh install.sh <skills-dir>` without network.
- colour band — a full-bleed committed field (lime loop, warm proof, cobalt install) that carries a section without cards.

## Signature move
- The lime-blocked "real loop" headline over slowly orbiting rings that echo the logo's loop arrow, followed by lime, warm and cobalt bands that carry loop, proof and install.

## Voice
- Tone: plain-spoken, evidence-first, a little punchier and more colourful than the first draft.
- Banned words: seamless, supercharge, unleash, elevate, empower, effortless, cutting-edge, next-gen, game-changing, world-class, all-in-one, AI-powered, guaranteed, autonomous, magic, 10x.
- Action names: "Install the kit", "Read the quickstart", "Copy command".

## Real content available
### Real facts (mine the whole source: page, footer, about, metadata, repo docs)
| Fact | Source (page/file) | Where it lands |
| --- | --- | --- |
| 41 plain Markdown skills, 22 adapted from eight MIT packs, 19 original | `README.md` lines 9, 119 | kit rows and searchable 41-skill catalog |
| Real-model adherence 11/11, DeepSeek `deepseek-v4.1-flash`, 2026-12-15 | `README.md` lines 54-56 | proof ledger |
| Benchmark token ratios env/vanilla 0.80 and 0.65; both arms 3/3; 3 replicates per arm; directional, one model | `README.md` lines 54-65 | proof table with limits |
| Install offline with `sh install.sh ~/.omp/agent/skills`; `--list`; `--uninstall`; no network install; works with omp, Claude Code or any Markdown skills directory | `README.md`, `docs/QUICKSTART.md` | install artifact and quickstart step 1 |
| Quickstart: three runs (install; one skill alone with tdd; the loop on a toy task), use-case routes, hosts and troubleshooting | `docs/QUICKSTART.md` | in-page quickstart section and extras |
| Done is `sh verify.sh` / ACCEPT plus verify; same gate in hook and CI | `README.md` lines 43, 135-143 | hero proof line, kit row and quickstart |
| Open source, MIT | `README.md` / repo license | footer |

- Copy contract: use only the facts above; no invented reviews, statistics or awards. Any missing claim is removed or marked `data-pending`; every stat carries `data-source`. No raw `.md` download links; external GitHub link is rendered HTML only.

## Real content source quality
- Facts are read from `README.md` and `docs/QUICKSTART.md` on this branch; benchmark limits are copied from the README's own "directional, one model" disclosure. No customer quotes exist; none are fabricated.
