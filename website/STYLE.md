# Style profile

## Product
- What it is, who uses it, device and frequency: **ai-environment**, a portable operating kit for AI coding agents, for developers and small product teams using omp, Claude Code or plain Markdown hosts; desktop and phone landing page, visited once to evaluate and install.
- Primary job (verb + object), and the success signal: **understand the kit and star it on GitHub**; success is a GitHub star on the real repo, with install/quickstart as quiet next steps.
- Conversion goal (primary conversion action asked in the gate): **star the ai-environment GitHub repository** at https://github.com/KoZsombat/ai-environment; the hero has one primary CTA "Star on GitHub" linking the real repo (no invented star counts); install and quickstart stay secondary.
- Platform and first viewport: single-file HTML/CSS/JS, local SVG assets, dark-only mode; sticky header in flow, then a dark vivid hero with the large "real loop" lime highlight, one primary "Star on GitHub" action, one quiet "Install the kit" link and sourced facts.
- Flow spec (multi-screen only): not applicable for this single landing page.
- Category trust conventions: show the **real gate command** (`sh verify.sh`), **sourced benchmark numbers with limits and date**, **offline install and full quickstart in the page**, and the **full skill catalog**; no invented social proof and no raw Markdown download links.
- Product stance (opinionated defaults we hold, genre lens, saturation gap): evidence first, plain words, professional craft; a committed dark technical-editorial field with one signature hero colour moment, not a multi-hue marketing page.
- Differentiator / one idea (only fits this subject): one portable loop from a vague request to a verified, evidenced change, now with the whole kit visible in-page.
- Visitor 5-second job (see/do): see a coding-agent operating kit with a real loop, colour and proof; install it or jump to the quickstart.
- Genre (internal lens, quiet/character/atmosphere/data/loud) + what the character/material is: restrained + data; the material is plain Markdown, terminal commands, a measured loop and 41 real skills.
- Retention stance (from gate/brief): none — marketing page default; no points, streaks, notifications, community or gamification.
- Retention details (only if the stance is habit/social/combined; otherwise "not applicable"): not applicable.
- Natural return moment (required for habit/social/combined; optional for none): not applicable; one-time evaluation visit.
- Payoff moment (highest-value delivery screen/object, framed as the real artifact) and its peak-end ending: the install command plus the in-page three-run quickstart; one clear next action.
- Figma source (file/frame URL and connected tool, or "unavailable — design board used"): unavailable — design board used; `scripts/figma_handoff.py` and `references/figma.md` added to the skill for future handoffs.

## Stack
- Framework / language: single-file HTML/CSS/JS; no framework runtime or build step.
- Styling system and token format: CSS custom properties derived from `skills/product-ui/scripts/palette.py --main "#1F6FEB"` in dark mode only; one token source.
- Existing components to reuse: `skills/product-ui/assets/tokens.css` token vocabulary and the local `website/logo.svg` mark; no component library.
- Dark/light mechanism: **dark only** (`html data-theme="dark"`, `color-scheme: dark`); no light override, theme toggle or `prefers-color-scheme` swap, per user request.
- Verify command: `sh tests/landing-page-test.sh && sh verify.sh`; browser proof with `skills/product-ui/scripts/check.mjs` at 1440x900 and 390x844.
- Target devices and font scale: desktop 1440x900 and mobile 390x844; comfortable type scale; rounded display with system fallback and mono for commands/labels/data.
- Figma source: unavailable — design board used (Figma phase added to `product-ui`, no Figma connection in this host).

## Style source
- Style answer (verbatim adjectives, avoids, likes): "it should look confortable rounded centralized a bit techy, no cards, no ai slop, some artifacts, a generated vector image as the bg like in https://ecc.tools/ also protoflow.ai is quite cool is also lowk cool and clean but no padding https://ploverlabs.ai/ this is also good with the hero and clean layout https://nolana.com/ if u could create the vetor bg images like here it would be amazing meetluminary.ai"; revised review: "no anims, no figma phase, the logo is ass, header isnt sticky, some paddings are off… the whole thing is boring it should have more personality and color in it"; "no md downloading every data should be in the site"; "logo should only be shown in the header and maybe in the footer but not in the hero again"; revision 3: "if i say only dark mode then u dont do light mode aswell with switch everything like this should already be considered as ai slop… now we got too much color i dont need every section to be a new color i just need it to have some with the bg color and some with the hero type like the nutrition and the shiplarp or ai env… also left border is kinda ai like… this lot of color mixing looks ass and chldish, it should look professional the hero is probably the only thing i like about the site"; "scrap all these lines bc u wont be able to test or lint wethere there are more next to each other which looks ass".
- Derived style values (type voice / shape / surfaces / density / motion / colour use): rounded display (`SF Pro Rounded`/`Avenir Next` fallback) and mono labels; one 18px base radius with circles only for dots; dark ground + one neutral tonal step; 18px controls; comfortable centered rhythm; purposeful hero entrance + slow orbit + scroll reveal; colour concentrated in the hero field/highlight/CTA/logo and tiny data accents, not section backgrounds.
- Visual direction: "Dark Loop Lab, restrained": hero keeps the lime highlight, vivid orbital vector field and moving rings; every other section uses the dark ground or a slightly lifted neutral tone with type-first layout, muted text and accent only on CTA, links, ratio values and logo; no coloured stripes, bars or pill labels.
- Primary reference style (ONE) and the mechanism taken from it: upstream design-skill `ai-environment` / nutrition-app previews (dark restrained sections, one stronger hero field, in-page skill catalog and source-backed proof); finish calibrated against `style-consumer-soft` and `style-glass-depth`, without copying layouts or assets.
- Other references researched and discarded: ecc.tools (kept vector-field energy, discarded density), protoflow.ai (kept clean proof rows, discarded extra sections), nolana.com (kept rounded calm depth, discarded soft glow), meetluminary.ai (kept generated vector-background idea, discarded illustration-heavy layout).
- Loves (verbatim): "the hero is probably the only thing i like about the site", "a generated vector image as the bg", "hero and clean layout", "comfortable rounded centralized a bit techy"; better previews `consumer-soft`, `glass-depth`, `ai-environment`, `nutrition-app`.
- Hates (verbatim): "no cards", "no ai slop", "boring", "too much color", "color mixing looks ass and childish", "left border is kinda ai like", "lines… looks ass", unrequested light mode/toggle.
- Conflicts and which side won: revision 2's multi-band lime/warm/cobalt sections lost to revision 3's professional restraint: keep only the hero's colour field/signature and use the dark ground/neutral tone for all other sections. Dark-only beats adding a light theme; no divider lines beats hairline separation; the hero design remains as the user approved it.

## Composition plan (required before tokens/markup; compose from the brief, never copy an exemplar)
- Hero family (centered launch / centered stage) and why: centered stage because the visitor's five-second job is one promise and two actions; the vivid vector field, lime-blocked "real loop" and moving orbit rings stay as the hero the user likes.
- Argument order (real content objects, not a default template): sticky header -> hero promise + lime highlight -> dark loop section (5 stages) -> neutral kit section (41 skills catalog with search/filter) -> dark proof section (surface ledger) -> neutral install section (surface command artifact) -> dark in-page quickstart -> quiet footer.
- Section rhythm (at least three distinct layouts on a marketing page): centered hero field, dark typographic loop rows (plain titles, no ordinal numbers), two-column kit + two-column neutral-surface skill catalog, split proof ledger on a surface, centered install artifact, spacious quickstart rows (equal copy column + artifact column, 40px row gap, 48px column gap) with two-column extras; widths stay consistent inside each row (all shared columns, no mixed full/narrow boxes); section labels are plain names (The loop, The kit, Proof, Install, Quickstart), never numbered.
- Shell decisions (nav, alignment, density, proof device, footer, fold): sticky dark header in normal flow with logo/wordmark and four in-page links (no theme toggle), right space; comfortable density; proof device is a real install command + dated benchmark table on one surface; footer carries in-page quickstart, kit anchor and GitHub link; no raw `.md` links.
- Signature move (unique to this subject): the lime-blocked "real loop" headline over slowly orbiting orbit rings; the rest of the page stays quiet and dark so the hero's colour is the single memorable moment.
- Content object -> layout (one real quote/value/number/attribute used as a layout element, not only a card): the **41-skill catalog** with live search/filter and the **0.80 / 0.65** token ratios in the proof ledger are layout objects; the install command is the closing artifact.
- Differences from closest exemplar (if 3+ fields matched, change at least two): differs from upstream ai-environment by a centered single-CTA hero, 41-skill searchable ruled catalog and an embedded quickstart without a multi-tab demo board; sections stay close to the dark ground rather than alternating full colour bands.

## Tokens
- Main colour (user's pick): `#1F6FEB`; dark theme contrast-tuned `--main: #5F95E8`, `--main-hover: #86B3F4`, `--main-subtle: #142846`, `--on-main: #081120`.
- Derived: dark accent `#C8F560` (palette golden-angle `#BDE85F` tuned to lime), accent-hover `#D9FB86`, accent-on `#0B1014`, accent-subtle `#2F3D16`; tone-light `#C4CCD9`, tone-dark `#082A5D`; dark ground `#0B0E14`, tonal step `#101623`, surface `#151B2B`, hero `#070A12`.
- Colour mode: golden-angle
- Secondary colour role (where the golden-angle accent appears with real area: hero atmosphere/arc, secondary surface band, product/illustration colour, one named emphasis): lime accent stays on the **hero** (field, highlight, primary CTA, logo background) and tiny data accents (proof ratio values, copy confirmation); spark `#FF855A` stays only in the hero orbit/trust dots and logo star; other sections use dark ground/tonal surfaces with neutral text and hairlines only where a control needs an outline.
- Brand mark (concept, background, colour roles, checker/proof path): "Loop burst": lime squircle background, ink loop arrow, cobalt core, coral 8-point spark; `website/logo.svg`; `python3 skills/product-ui/scripts/brand_check.py website/logo.svg` -> OK (7 shapes, 3 chromatic colours, background present).
- Type: rounded display family + clean sans fallback; mono for labels, commands, numbers; weights 400/500/600; display sizes clamp 34-94; UI 12/13/14/15/16/17/21/24.
- Size preference: comfortable
- Mode: dark only (no light variant, no toggle).

## Style lock
| Scale | Values |
| --- | --- |
| Spacing | 0, 4, 8, 12, 16, 24, 32, 48, 64, 72, 96, 120 (section padding clamp 72-120; equal top/bottom) |
| Type | 12/13/14/15/16/17/21/24 UI and command; display 34/42/54/94 clamp; weights 400/500/600 |
| Weights | 400, 500, 600 |
| Radius (max four) | 0, 18px base for every rounded surface/control/chip; full circle only for dots/step numbers |
| Elevation (border vs ring vs shadow) | Tonal surfaces (ground vs `--bg-subtle` vs `--surface`) and one soft shadow on the stuck header; controls keep a subtle outline; no decorative horizontal rules, divider lines, coloured stripes or card shadows |
| Motion (durations, easing, what never animates) | hero rise 640ms stagger 60-80ms, scroll reveal 620ms, orbit loops 46s/68s, hover 140ms, press 100ms; ease-out `cubic-bezier(.2,.7,.2,1)`; reduced-motion static; never animate layout or use transition:all |

## Overrides of house defaults (each with a reason)
- Centered hero and section headings override the left-aligned default because the user chose a centered, rounded landing.
- Unnumbered plain section labels and single-column spacious quickstart replace `01 / …` labels, numbered step badges and a compressed 3-column how-to grid because the user called numbered section labels AI-like and the quickstart too compressed.
- Dark-only output overrides the house two-theme default because the user requested dark mode only and called an unrequested light toggle/proof AI slop.
- Colour stays in the hero/one field and small accents; sections reuse the dark ground or neutral tone because the user rejected every-section hue mixing and coloured borders as childish.
- Sticky glass header with `data-stuck` shadow and a small mobile header overrides a static nav because the user requires a sticky header; no divider line needed.
- Every external `http(s)` link (Star on GitHub in hero, install and footer) opens in a new tab with `target="_blank"` and `rel="noopener noreferrer"`; all in-page links stay in the same tab.
- In-page quickstart and 41-skill catalog override raw Markdown download links because the user requires all data in the page; logo appears in the header and footer only.

## Decisions log
| Decision | Options (recommended marked) | Tradeoffs (UX / risk / cost / technical) | Stakes (decide carefully / clear answer / low-stakes) | Chosen | Why others lost |
| --- | --- | --- | --- | --- | --- |
| Theme scope | dark only (recommended) / dark + light toggle | dark only is simpler and matches the brief; a second theme adds code, screenshots and review surface unrequested | clear answer | dark only | user called unrequested light mode/toggle AI slop; `quality/unrequested-theme` enforces |
| Section colour system | dark ground/neutral tone with hero-only colour (recommended) / lime+warm+cobalt bands | restrained sections read professional and keep the hero dominant; colour bands flattened hierarchy and looked childish | decide carefully | dark ground + neutral tonal step; accent only on hero/CTA/data | user feedback on over-coloured bands and coloured borders |
| Separator lines | spacing/tonal surfaces (recommended) / hairline rules | spacing/tonal separation avoids unverifiable adjacent lines and reads cleaner; rules need manual review | clear answer | no decorative horizontal rules or coloured stripes | user asked to scrap the lines; lint cannot judge adjacency taste |
| Section numbering and instruction density | plain unnumbered labels + 1-column spacious quickstart (recommended) / 01-index labels + 3-column boxes | plain section names and roomy instructions read professional; numbered badges feel template/AI-like and 3 columns cramp prose/code | clear answer | plain names ("Quickstart") with 56px step gap and 20px+ code padding | user asked to remove numbers and said the quickstart was too compressed |
| Main colour | #1F6FEB (recommended) / #0A5CFF / green | blue matches repo badge and techy trust; green reads more verified but less brand-consistent | clear answer | #1F6FEB with dark tokens | user picked it; dark token keeps contrast |
| Conversion goal | GitHub star (recommended, user-stated) / install / quickstart | a star goal changes the hero primary CTA and proof emphasis; install/quickstart remain secondary | clear answer | Star on GitHub primary CTA linking the real repo | user explicitly stated the site goal is to star on GitHub; `plan_check.py` requires `Conversion goal:` |
| Hero composition | centered stage with colour field (recommended) / split / editorial | centered is direct; vivid field, highlight and orbit rings add personality | decide carefully | centered stage + lime highlight + orbit rings | user explicitly likes the hero; keep |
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
- tonal step — a small surface lightness change (ground → `--bg-subtle` → `--surface`) used to separate sections instead of colour bands or divider lines.

## Signature move
- The lime-blocked "real loop" headline over slowly orbiting rings that echo the logo's loop arrow; every section after it stays dark and neutral so the hero is the single colour moment.

## Voice
- Tone: plain-spoken, evidence-first, a little punchier and more colourful only in the hero; calm and professional below.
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
