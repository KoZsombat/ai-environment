# Slop taxonomy and checks

Slop is the statistical average of training data wearing a template: generically pretty, structurally empty and untrustworthy. One tell is fine if chosen on purpose; five together is the giveaway. This file separates tells the lint can prove (`scripts/design_lint.py`) from calls that need human judgment. Apply the motivated-move test to every element: does it orient, communicate state or guide attention? If it only announces craft, delete it.

Sources: Wikipedia “AI slop” (https://en.wikipedia.org/wiki/AI_slop), Anti Web Slop 8,341-site study (https://antiwebslop.com/en/blog/what-gives-away-ai-generated-websites), Sitepeel AI Slop Website Report 2026 (http://sitepeel.dev/reports/ai-slop-websites-2026), AI Native Operators (https://ainativeoperators.ai/blog/ai-slop-websites), Refactoring UI (https://www.refactoringui.com/), Deceptive Design (https://www.deceptive.design/), W3C WCAG 2.2 (https://www.w3.org/TR/WCAG22/), MDN prefers-reduced-motion (https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion), Stop AI slop 2026 playbook.

## Research findings added to the tells

- 8,341-site study (2026): the usual typeface appears on 57% of sites; template dark mode 30%; the same rounded corners on everything 29%; missing share image or description 29%. Sitepeel (126 pages, 2026): one default font everywhere 33%; frosted glass cards 22%; this year’s trendy geometric font 21%; tiny eyebrow label above every heading 21%.
- The old fixed site gallery caused one look regardless of prompt; this rewrite uses principles + user look words instead, with `design-allow` for deliberate exceptions. No blanket ban on Inter or purple: justify the choice or waive the warning.
- Study themes: sameness across industries, default dark modes, identical radii, missing social previews, invented proof, labels over every heading, glass cards, excess motion.

## Floor vs taste profile

Rules split into two tiers. **Floor rules** fail always and cannot be waived: accessibility/metadata (`quality/*`), fake-proof and dark-pattern rules, `type/body-size`, and `quality/reduced-motion-js`. **Taste rules** — dot markers, middle-dot chains, gradient text, pulse, `transition: all`, hover scale, manual line breaks, mixed radii and the style-system warnings below — are warnings by default and exit 0. `--strict`, or `--style DESIGN.md` with a line `style-profile: strict`, promotes taste warnings to failures; `style-profile: standard` (the default) keeps them as warnings, and the `--strict` CLI flag overrides the profile.

## Machine-checkable rules in `design_lint.py`

**Slop/copy/ethics (floor fails, taste warns — see the profile above):**

| Rule id | Tell | Fix |
| --- | --- | --- |
| `slop/gradient-text` (warn) | `background-clip:text` / `text-transparent` headline gradient | Solid ink; use weight/size. |
| `slop/gradient` (warn) | decorative linear/radial/conic gradients | Keep only masked fades, data encoding or one deliberate hero field. |
| `slop/aurora` (warn) | large blur glow blobs (`blur(40px+)` / `blur-2xl`) | Remove or use owned art/restrained field. |
| `slop/glass` (warn) | `backdrop-filter` / `backdrop-blur` everywhere | Fine on a sticky header/tab bar, not decoration. |
| `slop/purple` (warn) | default Tailwind purple/indigo/violet hexes/utilities | Choose a subject-earned accent or waive with reason. |
| `slop/pulse` (warn) | pulse/ping/blink animations on static elements | Animate only in-flight process with progress. |
| `slop/transition-all` (warn) | `transition: all` | List only changing properties. |
| `slop/hover-scale` (warn) | hover transform scale | Tone/position step; reserve scale for `:active`. |
| `slop/middle-dot` (warn) | middle-dot chains joining words | Commas, lines or separate elements. |
| `slop/dot-marker` (warn) | bullet/dot markers (`•`, `▪`, `●`), leading dot separators, small rounded pseudo-element dots | Remove the dot; use plain text, lines or spacing. | 
| `slop/arrow-label` (warn) | more than one arrow glued to a label | Keep at most one on the navigating control. |
| `slop/eyebrow` (warn) | wide-tracked labels / uppercase eyebrows | Sentence case; plain headings. |
| `slop/uppercase` (warn) | uppercase text | Sentence case; tiny status tokens only. |
| `slop/tiny-text` | font sizes below 12px | 12px floor for labels; 14–16 body. |
| `slop/emoji` | emoji as icons/decoration | One icon set or plain text. |
| `slop/fake-stat` | unsourced counts/ratings (`trusted by`, `10,000 customers`, `24/7`, `99.99%`) unless `data-source`/`data-pending` | Source it, mark pending or remove. |
| `slop/unsourced-proof` | review/testimonial/rating blocks or ★ ratings without provenance | Add real source/remove. |
| `slop/unsourced-community` | unsourced community/member counts | Source it or remove. |
| `slop/streak-guilt` | loss-framed streak copy | State reset plainly without guilt. |
| `slop/random-reward` (warn) | spin-to-win, loot boxes, mystery drops | Show what the user earns. |
| `slop/fake-urgency` | `only N left`, countdowns, `offer ends`, `hurry` | Remove unless sourced and real. |
| `slop/confirmshaming` | “No thanks, I don’t want to…” | “Not now” or neutral decline. |
| `slop/prechecked-upsell` | pre-checked upgrade/insurance/protection | Unchecked opt-in. |
| `slop/badge-inflation` (warn) | `99+` badge on static element | Real count or nothing. |
| `slop/placeholder-copy` | lorem ipsum, John/Jane Doe, Acme Corp, Feature one, TODO copy | Real copy or marked pending. |
| `slop/buzzwords` (warn) | seamless, supercharge, unleash, elevate, revolutionise, cutting-edge, next-gen, game-changer, world-class, effortless, blazing-fast, empower, unlock the power, all-in-one, reimagine | Say mechanism and result. |
| `slop/copy-formula` (warn) | “not just X, it’s Y”, “X is dead”, “the future of”, “say goodbye to” | Direct claim + evidence. |
| `copy/manual-break` (warn) | `<br>` inside body paragraphs | Separate paragraphs. |
| `copy/generic-button` (warn) | Submit, Get started, Click here, Learn more, Read more, Sign up, Try it | Name the action (“Create invoice”). |

**Style-system rules (from the playbook; warn unless noted — run `--strict` to fail):**

| Rule id | What it checks | Guide |
| --- | --- | --- |
| `type/family-count` (warn) | >2 named families (+mono allowed) | 1–2 families + mono for code/data. |
| `token/weight-scale` (warn) | >3 numeric weights | 2–3 weights. |
| `token/type-scale` (warn) | >6 fixed text sizes | 5 app / 5–6 marketing. |
| `type/body-size` (fail) | body font-size <14px | 16 reading / 14 dense. |
| `type/input-size` (warn) | input/select/textarea font-size <16px | 16px mobile inputs. |
| `type/line-height` (warn) | body line-height <1.4 or >1.8 | ~1.5 body. |
| `token/spacing-scale` (warn) | padding/margin/gap off 4/8/12/16/24/32/48/64/96 | Use the scale. |
| `token/radius-scale` (warn) | more than one corner radius value/token on a page | Pick one `--radius` and use it everywhere; never mix pills, soft cards and arches. |
| `token/shadow-levels` (warn) | >2 distinct shadows | 2 elevation levels max. |
| `token/raw-color` (warn) | raw hex outside token declarations | Name colours by job in tokens. |
| `motion/duration-long` (warn) | transition/animation >500ms | Press 100–160ms; modal ≤500ms. |
| `motion/ease-in` (warn) | bare `ease-in` | Ease-out enter/leave; ease-in-out on-screen. |
| `motion/layout-prop` (warn) | transitions on width/height/top/left/margin/padding | Transform/opacity; color props allowed. |
| `form/autocomplete` (warn) | text/email/tel/url/password input without `autocomplete` | Allow autofill/paste/password managers. |
| `quality/heading-order` (warn) | skipped heading levels | h1 → h2 → h3 in order. |
| `quality/meta-description` (fail) | missing/empty meta description | Share/search description. |
| `quality/social-meta` (warn) | missing OG title/description/image or Twitter card | Share preview metadata. |

**Accessibility/UX rules (fail unless noted):**

| Rule id | Fix |
| --- | --- |
| `quality/clickable-div` | Use `<button>` or `<a href>` with keyboard handling; no clickable div/span. |
| `quality/unnamed-control` | Visible text or `aria-label`/`title`/`aria-labelledby`. |
| `quality/img-alt` / `quality/img-size` (warn) | Real `alt` or `alt=""`; width/height to reserve space. |
| `quality/lang` / `quality/title` / `quality/viewport` / `quality/doctype` | Declare html lang, title, viewport, doctype. |
| `quality/h1` | One `<h1>` (zero fail; multiple warn; use h2 for sections). |
| `quality/focus` / `slop/outline-none` | Visible `:focus-visible` ring; `outline:none` fails unless a ring replaces it. |
| `quality/reduced-motion` | Motion has a `prefers-reduced-motion` path. |
| `quality/reduced-motion-js` | A JS file or inline `<script>` uses `requestAnimationFrame`/`setInterval` without a `prefers-reduced-motion` or `matchMedia(...reduced...)` guard in the same file. Add the guard, run a single static frame, or remove the loop. |
| `quality/landmark` (warn) | Add `<main>`. |
| `quality/placeholder-label` (warn) | Inputs have real labels, not placeholder-only. |
| `quality/zindex` / `quality/important` (warn) | Use a z-index scale; avoid `!important`. |

Escape: `<!-- design-allow: slop/glass deliberate header blur -->` or `/* design-allow: token/spacing-scale optical alignment */` on the offending line or line above; `--style DESIGN.md` reads `allow: rule-id, rule-id`. Floor accessibility rules (alt/lang/title/viewport/h1/focus/reduced-motion/reduced-motion-js/unnamed controls/clickable div/body size/meta description) and dark-pattern/fake-proof rules cannot be waived. Never waive without a one-line reason.

## Manual judgment (lint cannot decide)

- Three or more identical card rows, cards inside cards, or every section the same rhythm.
- Fake browser/phone chrome, generic dashboard mockups, invented logos or illustration walls.
- Centred-everything composition; no clear focal point or reading order; everything visible at once instead of progressive disclosure.
- Mixing several corner radii (pill CTA + 24px cards + arch art) instead of one `--radius`; dot bullets/dot separators before kickers or between words; coloured left/top border stripe on rounded panels; glows/blur blobs/glassmorphism as decoration.
- Default watercolor/painterly art when the brief never asked for it; framing illustration in a rounded box beside the hero copy instead of using it as the full-bleed background; full-bleed art or art drops sitting inside `.container`/padded sections or carrying margin/padding (unwanted cream bars around a strip); failing to add any full-width art drop when the theme earns one.
- More theme images or ambient motion than the user asked for; unchosen motion everywhere, animated body copy, or long animation without a reduced-motion stop/reason.
- A font chosen by reflex (Inter/Roboto/Geist/DM Sans/Satoshi everywhere) or cream background + trendy serif with no reason; same-font-everywhere default.
- Fade-up animation on every section; cards growing on hover; motion decoration with no state/story role; scroll-jacking/autoplaying loops.
- Template section order unrelated to the product’s argument; copy that could describe any competitor; no named mechanism/audience/real proof.
- Dark patterns lint misses: roach-motel cancellation, hidden costs, racing countdowns, bait-and-switch, difficult unsubscribe, default dark mode not requested, unrequested themes or mode toggles.
- Copied brand assets or remixed licensed art; reused site composition from an old reference gallery.

Quick test: swap your logo for a competitor’s. If the page still makes sense, it is generic. Could a competitor paste this line on their site? Rewrite it. Ask a stranger what it does after five seconds.
