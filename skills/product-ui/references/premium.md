# What premium means (and how to build it)

The benchmark showed what removing slop alone produces: clean, correct and generic. Premium needs positive moves on top: richness, a committed surface, a typeface with a voice, a product scene or real image/evidence when the subject has no product UI, and precision. Premium UI is sparse in ornament and dense in real content. Read the closest exemplar in `assets/exemplars/` before building, and match its level of finish: density, spacing, type scale, surface logic. Exemplars are calibration, not templates. Change the structure, palette, type and signature move to suit the subject, and never copy their content.

## 0. The three psychological gates

From Sam Crawford, "The Psychology of Premium Websites" (15 Feb 2026, https://www.youtube.com/watch?v=f2mGqlLLqok; 50 ms claim traces to Lindgaard et al. 2006): perception is mostly set before the visitor reads, so build three gates rather than adding decoration.

- **First 50 ms — one halo (hero effect):** one focal idea in the first viewport, one primary pill action matching the brief's recorded **Conversion goal** plus at most one quiet action, real product/owned image/evidence, weight-500 display type, no competing badges, chips, carousel dots or a saturated second CTA above the fold. A GitHub-star goal makes "Star on GitHub" (real repo link, no fake counts) the primary action; install/quickstart stays quiet. Near-monochrome committed grounds are valid when the owned render/material carries the single warm accent (Revolut Business).
- **Cognitive fluency — reduce load:** one claim per section, one short paragraph, at most six short bullets, one CTA; repeated vertical rhythm, generous gutters, muted proof strip, plain labels; no nested cards or decoration competing with the task. Ease of parsing reads as quality.
- **Peak-end — micro-feedback and a clear ending:** hover tone step (80-140 ms), press `scale(.98)`/translate, visible focus ring, one real product moment or state transition, and an immediate in-place confirmation at the end of every flow with the next action named. In product loops, the highest-value delivery (recap, report, receipt) is the peak-end surface: frame it as the real artifact, reveal real data, and place the next real ask at the peak. Reduced motion shows the end state instantly; no fake loops or dead play buttons.

## 1. Fill the frame
Emptiness reads as unfinished, so measure it: `shot.py` prints what share of the first viewport is blank, and flags a phone screen above 35% and a desktop screen above 50%.
- **Phone:** the first screen holds a hero object or hero composition (real UI, owned image, or type plus proof) and at least two more modules, and content runs down to the tab bar. A list with two rows and a void under it is a demo, not a product. Populate with real secondary content, not filler.
- **Desktop marketing:** the hero uses the full grid: copy on about 7 columns and proof, command or evidence on about 5. Product-UI subjects start the product scene inside the first viewport and crop it by the fold. Non-product subjects fill the same viewport with typographic scale, an owned image or proof data (ruled evidence, a dated ledger, a sourced number) on the grid. Text alone in a 40% void fails; a filled typographic or evidence-led composition does not.
- **Desktop app:** a real shell (sidebar or top bar, header with the primary action, summary strip, then the work surface). Empty states are for empty data, not for layout you didn't finish.
- **Retention is conditional, never a default:** rich content ≠ more mechanics. No default gamification, points, streaks, leaderboards or community; add them only when the question gate records a `Retention stance` of `habit`, `social` or `combined` in `STYLE.md` (`none` is the default for marketing pages, quiet work tools, utilities, one-off flows and admin tools). Earned deterministic progress is allowed; loss-framed or guilt copy and random payout mechanics are not, in non-gambling products.
- No mental renderer? Add up block heights against 844px and 900px before you finish and fill the gap.

## 2. One committed surface per screen
Pick the one object or type block the screen is about and give it a committed field (a deep tonal block, an accent field, a product panel or image on a tone shift). Everything else is quiet. A screen where every panel is a white card with the same shadow has no hierarchy. Squint test: you should see one dominant shape or type mass, two or three tonal levels, and nothing else.

## 3. A typeface with a voice
Default Inter on white is the generic tell. Choose a family for the subject, load it with `font-display: swap`, and keep a full system fallback so the page still holds without the network (always test with the fallback).

| Subject | Pairing | Notes |
|---|---|---|
| Developer tools, infra | Geist + Geist Mono | precise, neutral; mono for data and commands |
| Dense product UI | Inter Tight (display) + Inter | tight display, calm body; weight 500-600 |
| Fintech, consumer money | Manrope or Plus Jakarta Sans | friendly geometry, strong numerals; 700 for amounts |
| Editorial, research, docs | Fraunces or Source Serif 4 + Inter | serif for headings and long copy only; avoid the cream and terracotta reflex |
| Enterprise, technical | IBM Plex Sans + Plex Mono | sturdy, distinctive digits |
| Brand-forward, playful | Bricolage Grotesque or DM Sans | one characterful display, plain body |
| Premium, hospitality | a high-contrast serif display + a refined sans | thin lines, wide spacing, slow fades |

Type moves that read expensive:
- Display at 5 to 6 times body size on text-led marketing heroes (`clamp(48px, 8vw, 104px)`), weight 500-600, tracking about -0.03em, line-height 0.96-1.05. Body 16-19px at 1.5. At least a 2.5 times jump between h1 and body. When an artifact, still or evidence block carries the scale, headings stay quiet (26-36px) and the one huge type moment is the closing CTA.
- Three levels of ink (primary, secondary, tertiary) and no more than five type sizes in an app.
- Mono only for data. Tabular figures in columns; proportional for a lone hero amount.
- Balance headlines (`text-wrap: balance`); keep measure 65-75ch (hard cap 80ch; `check.mjs` flags estimated >85ch/line as measurement tolerance).

## 4. Depth recipes (copy, then adjust)
- **Flat tonal:** panel on ground, a 4-6% lightness step, no border. Default for modules inside an app.
- **Ring:** `box-shadow: 0 0 0 1px var(--line)`, hairline edge for cards and inputs.
- **Float:** `0 0 0 1px var(--line), 0 1px 2px rgba(0,0,0,.05), 0 8px 16px rgba(0,0,0,.06), 0 32px 64px rgba(0,0,0,.10)` for menus, popovers and the product scene.
- **Dark raised:** surface one step lighter than the ground plus `inset 0 1px 0 rgba(255,255,255,.05)`; no coloured glow.
- **Bar glass:** blur only on a sticky header or tab bar, over a 90% ground colour and a hairline.
Never border plus blurred shadow on the same edge.

## 5. Colour with intent
- Derive the set from the user's main colour with `scripts/palette.py --main "#HEX"` (golden-angle mode: accent = main hue - 137.5°, tone-light = saturation - 61.8 points at 81% L, tone-dark = lightness x 0.382) or, for an existing brand colour the client keeps, `scripts/palette.py --main "#HEX" --tonal` (tonal mode: same hue ±10°, no golden-angle rotation; tints/shades and desaturated same-hue values), then add one committed field colour from `--tone-dark` or `--tone-light` if the surface calls for it.
- **Tonal mode (existing brand colour):** hero/atmosphere colour stays on the kept hue; soften only when the existing hue fights the category or mood, golden-angle otherwise. In tonal mode a committed `--tone-light`/`--tone-dark` field replaces the 15–35% accent-area rule. Record `Colour mode: golden-angle | tonal` in `STYLE.md`.
- A page has: ground, panel, tone, ink (3 steps), one main colour, one derived accent used at most once as a named emphasis, soft status colours as chips (soft fill, strong text, never colour alone).
- **Colour restraint on marketing sections:** the hero or one atmospheric field can carry the signature colour; every other section reuses the page ground or neutral tone with accent only on type, CTA, links and data marks. Do not give each section its own full-bleed hue, gradient band, coloured left/top stripe or pill label; that mixing reads childish and generic. Match the configured calibration exemplar's restraint.
- **No numbered section labels or step badges:** `01 / The loop`, `05 / Quickstart`, "Step 01" and index pills read as template/AI scaffolding. Use plain short section names ("The loop", "Proof", "Quickstart") and let heading hierarchy carry order; reserve numbers for real data (`41 skills`, `0.80`). `quality/numbered-section-label` fails landing pages with these labels.
- **External links leave the page:** every `http(s)` link (GitHub star, docs site, social) opens in a new tab with `target="_blank"` and `rel="noopener noreferrer"` plus a visible external cue/icon or label; in-page anchors and internal links stay in the tab. `quality/external-link-target` fails a missing target.
- **How-to sections need room:** a quickstart or instruction block is not a 3-column compression exercise and not a 3-screen single-column scroll either. Use spacious equal copy + artifact rows on wide screens (or 1-2 columns), 72-120px section padding, 32-44px between rows, 16-20px in code/prompt blocks and 14-16px text; keep widths consistent inside a row — all shared columns or all full-width, never a mix; if a screenshot shows text or code boxes touching, add space before adding content; if the last section is disproportionately tall, switch to copy/artifact rows rather than shrinking every gap.
- **Mode fidelity:** implement only the mode the brief asked for. A dark-only brief gets no light CSS block, no theme switch, no `prefers-color-scheme` auto-swap and no light screenshots; ask before building a second theme. Unrequested theme switching is slop, not extra craft.
- Alternate two grounds down a long page; don't use pure white or pure black pages; tint neutrals toward the brand hue.
- Data colours (charts, category bars) come from the main ramp plus neutrals, not a rainbow.

## 6. Show the real subject
The subject decides what "real" means; never substitute decoration for either branch.
- **Category trust test:** before choosing imagery or proof, name the 2-3 conventions a buyer in this category expects (in-use/context photography, product on a real surface, named source, dated numbers, real people) and confirm each is present or deliberately replaced with a stated reason recorded in `STYLE.md`. This test feeds the audit.
- **Stock ban scope:** never stock-people illustrations or generic AI people — but owned or commissioned lifestyle photos of the real product in use are expected, not banned, where the category trusts them.
- **Product-UI subjects:** build the product as live HTML at real scale and populate it: 6-12 realistic rows, one selected, one failed or pending, a diff or a chart, a primary action. Include a real command, payload or amount so it explains itself. Never a gray placeholder, never a fake browser or terminal frame with invented output, never two sample rows. Use plausible, internally consistent fixtures (totals equal sums, dates in order, names from more than one locale). A composed static still (accurate chrome, real strings, state variety, deliberate crop) can carry proof when a still is the honest artifact; at most one genuinely interactive artifact per page, only if it earns it. No hover or pointer affordance on a still, no dead play buttons.
- **Non-product-UI subjects** (services, consulting, manufacturing, open-source, studios, venues, campaigns): the real evidence is the product. Show typographic scale, an owned or commissioned image, a dated ledger, real measurements, a sourced number, work samples or one simple meaningful diagram. Do not invent a dashboard, console, terminal or browser frame; a fake product artifact on such a site is AI slop. Restrained hierarchy is allowed to carry the page: when a still or evidence block carries the scale, headings stay quiet (26-36px), and the one huge type moment is reserved for the closing CTA.
- **People are imagery.** When the screen shows a person (collaborator, invitee, reviewer, testimonial), use a portrait — an inline SVG portrait or data-URI image — in a consistent crop and radius. Initials in a muted circle are a fallback for missing photos, not the default look; a page of gray initials reads generated.

## 6a. Product stance, evidence, and failure recovery
- **Authored defaults:** the UI quietly shapes behavior. Hide rarely used fields until set instead of showing them all; assign one owner per item; size inputs to the desired output length (a small comment box, not an essay page); offer health/status pickers that scan across many items; remove templates where freeform + derived data is better. Put a line in `STYLE.md`: "defaults we hold" and one deliberate easter egg/joy note for the genre.
- **Design theater check:** every claim in the product needs visible evidence. Walk each state and confirm: what just happened is visible in place, it can be undone when reversible, and the next step is named. If the system is working, say what it is doing in words (named steps, not a mute spinner).
- **Continuity:** after building, use the flow as a real user for an hour and write down every seam where it stops feeling like one product. Repeated states share one pattern and one component: quota/limit copy with exact count and refresh date, one error format, one permission pattern. Screen 80 is read next to screen 1.
- **Failure as premium:** failure recovery (service recovery paradox) can leave users happier than before. Break the product on purpose: offline mid-flow, failed payment, empty lists, expired link, revoked access. Failure state = what happened + what it affects + recovery action (check balance, retry, contact) beside it. Calm plain language; keep data entered.
- **High-stakes approachability:** for finance, crypto, health, insurance and security: warm visuals, plain-language explanations, flows for non-pros, smooth feedback on security/onboarding steps; polish is the trust signal.
- **One owned material:** atmosphere products pick a single owned material/image/object and repeat it across home, score, ads; full-screen imagery or a real 3D object, slow motion, little text, sound as design. Still no stock-people art, generic AI orbs, or decorative 3D renders.
- **Character feedback (character-led products only; never default):** apply only when a character is core to the loop and the brief/gate records a character direction (style/genre lens `character`) or a `habit`, `social` or `combined` retention stance; otherwise skip and never add one to a quiet/work tool. Retention stance governs streaks/leaderboards/community, not whether a character may exist. A mascot/character must have a job in the product and visible state changes tied to user action; a character in the corner is decoration. Reactions are state-driven and never shame gaps: worry/discouragement only for a fixable in-progress state; after a missed day or broken streak the character is neutral/welcoming and recovery is one tap with no penalty. State-triggered expression/idle motion is allowed, with static-expression fallback under reduced motion; celebrate small wins with a budget (character reaction, streak/level movement), never confetti for routine actions. See `references/surfaces.md` §16.

## 6b. Art direction with imagery and media
- **Let media carry the feeling.** In atmosphere/editorial/hospitality genres the imagery is the colour: warm tonal ground, few bright UI accents, interface steps back, short serif display + clean heavier sans for practical facts, price/dates short at the end. This is a documented style override when it replaces the usual accent area — keep contrast, focus and status legible.
- **Own the image system:** assign 3 colours across objects, keep one recognisable object consistent with a reference image, prompt camera/lens/film and soft daylight/low contrast/fine grain for generated stills, and make about 1 in 5 images black-and-white to stop a warm palette going monotone. Grade/duotone supplied photos to the same family; never mix unrelated stock looks.
- **Responsive art direction:** separate desktop and mobile crops/frames (`<picture><source media>`), vertical video for phones, poster + muted `playsinline` loop for ≤8s clips, `preload="metadata"`, lazy below fold; compress and size every asset. A wide hero video cropped to a phone loses the scene; cut a vertical version.
- **Scroll as pace:** scrub a short clip or image sequence with scroll so the visitor controls speed (never scroll-jack), or reveal steps as the media reaches beats. Reduced motion shows the poster/steps statically and the page keeps all content.
- **Photo/visual sourcing:** prefer user-owned or commissioned assets; never stock-people illustrations, generic AI orbs or decorative 3D renders. If using generated assets, record prompts/seeds in the project so the set can be reproduced, and keep a B&W/colour mix as a deliberate rhythm.

## 7. Finish details that read expensive
Consistent icon stroke (1.6px) and size; 8px grid with optical corrections; spacing and tonal surfaces instead of boxes and decorative horizontal rules; selected state with a soft accent fill; numbers formatted by locale and aligned; one focus ring style; matching control heights; `::selection` and caret tinted; transitions on the properties that change; skeletons shaped like content; empty states with one action; a favicon, title, meta description and theme-color; dark mode designed, not inverted. Hover is a quiet one-step tone change on interactive pills, rows, cards and copy boxes, never on static stills; no dead play buttons; proof carries dates, names/roles or sources. See `details.md` for the full list.

## 8. Premium tests (run before delivering)
1. **Squint:** one dominant shape or type mass, 2-3 tonal levels.
2. **Fold:** at 1440x900 and 390x844 the hero's evidence (product scene, owned image, proof data or type composition) and the primary action are both visible, and the first viewport is filled.
3. **Void:** `shot.py` reports under 35% empty (phone) and 50% (desktop); a filled type/image/evidence hero passes, a centred box in a void does not.
4. **Swap:** replace the product name with a competitor's. If nothing else would change, it's a default.
5. **Remove the copy:** structure alone should still say what the page is for.
6. **Level of finish:** put it beside the exemplar. If yours looks like the wireframe of it, keep going.
7. **Counts:** at most five type sizes, one main colour, one derived accent used at most once, three surface tones, four radii.
8. **Break it:** offline mid-flow, fail the key action, empty the data — does the failure state name what happened and the recovery action without losing input?
9. **Continuity:** compare screen 1 and screen 80; repeated states use one pattern with exact counts/dates.
10. **Evidence:** every promise in the UI has visible proof; every action shows what happened, offers undo, and names the next step.
11. **Subject fit:** product-UI subjects show the real product; non-product subjects carry typographic scale, an owned image or real evidence and contain no invented dashboard/console/artifact. At most one interactive artifact, no hover affordance on stills, no dead play buttons.
12. **First-viewport halo:** `check.mjs` reports the visible primary/secondary actions, badge/chip groups, carousel dots and nav link count above the fold at 1440×900 and 390×844. More than one marketing primary action in the hero fails unless the brief carries a `data-hero-waiver` reason; app/demo shells and internal artifact controls (`[data-artifact]`) are not marketing CTAs. Keep focal-quality judgement manual.
13. **Art backdrop:** generated/full-bleed art is optional, never default. It needs a local asset or deterministic SVG/CSS fallback, a focal crop, alt/role, a declared contrast treatment (`data-contrast="scrim|panel|contained"`) and no remote image URL; see `references/art-backdrops.md` and the `quality/art-remote`, `quality/art-missing` and `quality/art-contract` lint rules.

## 9. De-slop audit (15-point manual checklist)

Use when a page looks generically AI-made; deterministic rules catch the unambiguous lines, the rest stay manual:

1. Delete the tiny label above the headline (manual; eyebrow warning is advisory).
2. Lose the italic emphasis word (lint `slop/italic-headline`).
3. Pick a font that fits the brand (gate + style translation, not the default Inter on white).
4. Say what you actually do, with a concrete noun and verb (copy audit).
5. Make the headline big enough to hold the viewport (manual, check against the exemplars).
6. Swap beige/default paper for a real colour where the brief has one (palette + second-wave advisory).
7. Add one big photo, owned image, generated art backdrop or real product artifact (manual; optional art path in `art-backdrops.md`).
8. Have one primary button that says what happens when it is clicked (lint copy + `check.mjs` halo gate; documented `data-hero-waiver` only when the brief pins two).
9. Keep three links in the menu (check.mjs halo report; trim to three unless the information architecture needs more).
10. Put your name on it (real brand mark, title and footer).
11. Delete any stats AI made up (lint unsourced proof; `data-source`/`data-pending` or remove).
12. Break up matching cards (lint advisory card-grid; use ruled rows, bands or a split).
13. Show your prices upfront when pricing exists (manual; no hidden pricing).
14. Cut the text in half; lead with the claim (manual, read the rendered fold).
15. Add real reviews only; delete invented testimonials (claims audit; never invent proof).
16. Delete ordinal section labels and step badges ("01 / The loop", "05 / Quickstart") and compressed multi-column how-to blocks (manual + `quality/numbered-section-label`; plain section names and roomy single-column instructions).

Non-deterministic items stay manual. Do not add a new automated gate per line unless the failure is unambiguous and a negative fixture proves it.
