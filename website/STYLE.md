# Style profile

## Product
- What it is, who uses it, device and frequency: **ai-environment**, a portable operating kit for AI coding agents; developers, students and senior engineers evaluating the kit on desktop and phone.
- Primary job (verb + object), and the success signal: **feel the chase and star the repo**; success is a GitHub star on the real repository, with install and first-run as the next steps.
- Conversion goal (primary conversion action asked in the gate): **star ai-environment on GitHub** at https://github.com/KoZsombat/ai-environment; hero primary pill CTA "Star on GitHub" (real repo, no invented star counts); final scene repeats the star CTA.
- Platform and first viewport: single-file HTML/CSS/JS and local SVG illustration; dark-only, story-led full-viewport hero with a painted kid running after a kite in a park and an editorial headline on the left.
- Flow spec (multi-screen only): not applicable for this landing page.
- Category trust conventions: real gate command `sh verify.sh`, the 41 real plain Markdown skills, dated benchmark data with limits, offline install, quickstart in page; no invented proof or reviews.
- Product stance (opinionated defaults we hold, genre lens, saturation gap): evidence-first developer kit wrapped in a cinematic, playful story; big Luminary-like editorial type and tall scenes, with light, cheap motion instead of slow blocking animation.
- Differentiator / one idea (only fits this subject): the operating environment that turns a kid's excitement and a coding agent's tools into a repeatable loop that ends in proof.
- Visitor 5-second job (see/do): see a kid chasing a kite, read that ai-environment gives coding agents the environment to chase and prove ideas, and Star on GitHub.
- Genre (internal lens, quiet/character/atmosphere/data/loud) + what the character/material is: atmosphere + character + data; a painted park story (kid, kite, wind, star) carrying a real developer kit.
- Retention stance (from gate/brief): none; one-time evaluation visit; no points, streaks, communities or notifications.
- Retention details (only if the stance is habit/social/combined; otherwise "not applicable"): not applicable.
- Natural return moment: not applicable (none).
- Payoff moment: the final painted star-touch scene with the "Star on GitHub" pill; peak-end is the star reached.
## Stack
- Figma source: unavailable — design board used. Design board `init` (`/tmp/landing-test-board`, five directions) and `apply` with base `direction-3` committed-field exited 0; no candidates shipped.
- Stack: single-file HTML/CSS/JS, local SVG scenes, dark-only, no framework or network install.
- Verify command: `python3 skills/product-ui/scripts/design_lint.py website/index.html`; `bun skills/product-ui/scripts/check.mjs website/index.html --scheme dark --out docs/evidence/landing-page/ui-check`; `python3 skills/product-ui/scripts/plan_check.py website/STYLE.md --new`; `python3 skills/product-ui/scripts/brand_check.py website/logo.svg`.
- Target devices and font scale: 1440x900 and 390x844; comfortable density; system display sans, clean body sans, mono for commands and skill names.

## Style source
- Style answer (verbatim adjectives, avoids, likes): "Okay so it should tell a story with generated pictures like what is in the hero of this site i like the style, but it should be a kid facing bakwards running after a kite in a park that should be a metaphore as a kid is excited has a lot of creativity and wants to do stuff heres the example of the kind of drawing https://ecc.tools/ this hero. Also https://ecc.tools/ is a competitor and we need to make our repo and site more impressive but obviously we cant show numbers yet so match and have better explanation / content and data where we can to show off our product and to make the site more impressive make it look similar to this: https://meetluminary.ai/ i realy like all the layouts the branding everything about this site the only thing i dont like is the always expensive slow animations that messes up the ux, but it does tell a story which i like and i want u to do with the bg and the content is should animate and move the bg pic with what is the content on the site most sections tall like maybe even vh tall and at the end it should be the kid touching the star and the star github redirect button also there. so it should mainly look like luminary's site but with less expensive and slow anims with the painting style and content of ecc but also with luminosity layout everywhere"; main colour "something like #228cf5"; constraints "all ai stuff, cards, borders, numbered things, dots, lines".
- Derived style values: huge left-aligned uppercase display type (weight 600, tight tracking), warm off-white ink on near-black blue, one main blue #228CF5 and derived lime accent #D3F064, full-bleed painted scenes with dark left/right scrims, pill CTAs only, underlined text links, tall sections (90-110svh), cheap transform/opacity scene drift and content rise, no cards, no borders, no numbered steps, no decorative dots or lines in the UI.
- Visual direction: "The Chase": painted park scenes tell kid -> kite -> wind -> star; Luminary-style massive editorial layout and near-black cinematic fields carry the product explanation and proof.
- Primary reference style (ONE) and the mechanism taken from it: meetluminary.ai — left/top huge display headline, thesis paragraph, one solid pill CTA plus underlined link, dark committed fields and tall story-driven sections; reinterpreted with a painted story and lightweight motion.
- Other references researched and discarded: ecc.tools (kept painterly child-running-after-kite hero story and creative energy; discarded its dense/utility look); prior generic tech landing (discarded).
- Loves (verbatim): "i really like all the layouts the branding everything about this site", "tell a story with generated pictures", "kid running after a kite in a park", "at the end it should be the kid touching the star", "star github redirect button also there", "less expensive and slow anims".
- Hates (verbatim): "always expensive slow animations that messes up the ux", "all ai stuff", "cards", "borders", "numbered things", "dots", "lines".
- Conflicts and which side won: user constraints beat house defaults: no cards/borders/numbered labels/dots/decorative lines; the painting use of natural kite string/limbs stays content not UI decoration; dark-only overrides any light default; one pill CTA + underlined link per Luminary; no heavy scroll-scrub, only cheap transform/opacity.

## Composition plan
- Hero family: centered-stage no; left/top editorial hero over full-bleed painted park scene (Luminary left/top headline, thesis, one pill CTA + underlined link).
- Argument order: story hero (chase) -> why the wind/environment matters -> what's in the kit (41 skills) -> the loop -> proof with limits -> first run in page -> final star-touch scene + Star CTA -> footer.
- Section rhythm: full-bleed hero scene, right-aligned story scene, dark typographic kit/data field, tall unnumbered loop word-sequence, large numeric proof field, open typographic first-run rows, full-bleed star-touch final scene; each section 90-110svh.
- Shell decisions: sticky dark glass header in flow with new kite-and-star logo + wordmark and four in-page links; no theme toggle; footer logo + wordmark, GitHub and first-run links; hero art starts below header; no borders or divider lines.
- Signature move: the painted story of the kid chasing a kite through the wind to finally touch the star; the Star on GitHub pill appears in the hero and again at the star-touch payoff.
- Content object -> layout: real `41 plain Markdown skills` and benchmark numbers (`11/11`, `0.80`, `0.65`) become huge display typography in the kit/proof sections; the install command sits as plain monospace text in the first-run section.
- Differences from closest exemplar: Luminary's warm arc is replaced by a painted kid/kite/star narrative; layouts are a mix of full-bleed painting and open editorial fields, with no cards and no bordered panels.

## Tokens
- Main colour (user's pick): `#228CF5`; dark tokens: `--bg: #060910`, `--bg-subtle: #0A111D`, `--surface: #0E192B`, `--text: #F4F1E8`, `--text-muted: #B2BDD0`, `--text-faint: #8391A8`, `--main: #228CF5`, `--main-bright: #64AAF0`, `--main-deep: #0B3F7D`, `--on-main: #04070F`, `--accent: #D3F064`, `--accent-deep: #8FAE2B`, `--accent-on: #0D0E0F`.
- Derived: palette.py `--main "#228CF5"` golden-angle accent `#D3F064` (dark), main contrast `#64AAF0`, tone-dark `#053666`, tone-light `#C0CFDD`; light tokens unused — dark-only.
- Colour mode: golden-angle
- Secondary colour role: lime accent appears as the kite/star/energy in the three painted scenes, the single highlight word in H1, proof ratio values and small CTA/hover emphasis; blue main fills sky fields/primary pill CTA/links; warm off-white ink; no third chromatic UI accent (warm skin/cream only inside illustration).
- Brand mark: new loop-free kite-and-star mark `website/logo.svg`: dark blue squircle background, blue kite diamond with warm-white top wing, lime four-point star, warm-white ribbon tail; no strokes; passes `brand_check.py`; shown in header and footer, not hero.
- Type: system display sans for huge uppercase headlines (clamp 64-150px, weight 600, line-height .84, tracking -0.045em), body Avenir Next/Helvetica, mono for commands/skill names; sizes 12/14/16/18/20/24 UI plus display 44/72/112/150; weights 400/500/600.
- Size preference: comfortable
- Mode: dark only (no toggle, no light CSS, no prefers-color-scheme).

## Style lock
| Scale | Values |
| --- | --- |
| Spacing | 0, 8, 12, 16, 24, 32, 48, 64, 96, 128; section padding-block clamp(96px, 12vh, 150px) |
| Type | UI 12/14/16/18/20/24; display clamp 44-150; weights 400/500/600 |
| Weights | 400, 500, 600 |
| Radius (max four) | 0 and 999px pill for CTAs only; no cards or panels |
| Elevation | no borders, no divider lines, no card shadows; sticky header uses translucent dark field + soft shadow when stuck |
| Motion | hero/text rise 700ms stagger 70-110ms; scene drift 16-22s alternate transform/opacity only; reveal 700ms; hover 140ms; press 100ms; reduced-motion static; no scroll-jacking, no expensive filters |

## Overrides of house defaults (each with a reason)
- Dark-only because the user chose dark; no light toggle or prefers-color-scheme.
- No cards, borders, numbered steps, dots or decorative lines because the user listed them as hates; separation comes from full-bleed painting, dark grounds, spacing and giant type.
- Painted full-bleed scenes over every major story beat (hero, wind, final star) because the user asked for generated illustration/story and Luminary-like tall sections.
- Left/top huge uppercase editorial hero + one solid pill CTA + underlined link override the centered default because the user asked for Luminary's layout/branding.
- Lightweight scene drift (transform/opacity only) instead of elaborate scroll scripts/filters because the user rejected slow expensive animations.

## Decisions log
| Decision | Options (recommended marked) | Tradeoffs | Stakes | Chosen | Why others lost |
| --- | --- | --- | --- | --- | --- |
| Goal | GitHub star (recommended, user) / install / signup | changes hero CTA and proof emphasis | clear answer | Star on GitHub in hero and final payoff | user explicitly said "github star, be very impressed" |
| Ground/mode | dark-only #060910 + #228CF5 (recommended) / light / both | dark fits Luminary cinematic scene; no toggle adds unrequested craft | clear answer | dark-only | user chose dark and hates AI slop/unrequested extras |
| Story art | local painted SVG scenes (recommended) / stock / none | hand-authored local scenes are deterministic, offline and tie kid->kite->star; need real drawing effort | decide carefully | hero-kite, scene-wind, scene-star | stock/remote banned; no image tool connected; local SVG matches painting style |
| Layout | Luminary editorial full-height sections (recommended) / centered cards / grid | tall story sections need tight typography and good pacing; no cards means hierarchy from type/scene | decide carefully | left/top editorial + full-bleed scenes + big data type | user asked for Luminary layouts and no cards |
| Motion | cheap transform/opacity drift + rise (recommended) / scroll scrub / none | cheap motion keeps story alive; scroll scrub/filters risk UX cost | clear answer | CSS scene drift + IntersectionObserver reveal | user rejected expensive slow animations but wants bg/content motion |
| Section colour | dark ground fields with painted scene colour (recommended) / per-section bands | keeps premium dark coherence; one blue/lime palette | clear answer | dark fields; accent on type/CTA/data | user hates colour mixing/childish |

## Open decisions
- none

## Terms
- loop — request to spec, approve, build, review, verify, proof.
- star — GitHub star on `KoZsombat/ai-environment`, not a UI star icon.
- wind — the operating environment that lets an agent's tools carry an idea to proof.
- scene — a local painted SVG illustration in `website/assets/`.

## Signature move
- The painted kid-chasing-a-kite story that climbs through wind and loop to the kid touching the star, ending on the same Star on GitHub pill.

## Voice
- Tone: big, warm, imaginative, confident, concrete; never buzzwords or fake proof.
- Banned words: seamless, supercharge, unleash, elevate, empower, effortless, cutting-edge, next-gen, game-changing, world-class, all-in-one, AI-powered, guaranteed, autonomous, magic, 10x.
- Action names: "Star on GitHub", "See the loop", "Copy install".

## Real content available
### Real facts
| Fact | Source | Where it lands |
| --- | --- | --- |
| 41 plain Markdown skills, 22 adapted from eight MIT packs, 19 original | README.md | kit huge number + skill groups |
| Real-model adherence 11/11, DeepSeek deepseek-v4.1-flash, 2026-12-15 | README.md results | proof field |
| Token ratios 0.80 and 0.65; both arms 3/3; 3 runs; directional, one model | README.md results | proof field with limits |
| Install offline `sh install.sh ~/.omp/agent/skills`; `--list`; `--uninstall`; works with omp, Claude Code or plain Markdown folder | README.md, docs/QUICKSTART.md | first-run section |
| Quickstart: install, one skill alone with tdd, the loop on a toy task | docs/QUICKSTART.md | first-run section embedded in page, no raw .md links |
| Done is ACCEPT exit 0 plus `sh verify.sh` | README.md, docs/QUICKSTART.md | loop + proof sections |
| Open source, MIT | README.md | footer |

- Copy contract: use only sourced facts/numbers above; no invented reviews, customer logos, star counts or metrics. All external http links target="_blank" rel="noopener noreferrer".

## Real content source quality
- Facts are read from README.md and docs/QUICKSTART.md in this repo; benchmark limits carry the README's "directional, one model" disclosure and date.
