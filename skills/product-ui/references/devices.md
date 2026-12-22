# Signature devices (marketing pages and heroes)

A device is a named, implementable technique that makes a page memorable. "Clean" and "modern" are not devices. Pick ONE signature move and at most two supporting devices; ship every one you pick, with its fallback. Boldness in one place, quiet everywhere else.

## Hero rules
- **Quality floor (every hero, every subject):** headline of 3-7 words, one lead sentence, one proof (a real command, file name, sourced number or dated fact), one primary action plus at most one quiet secondary, first viewport filled and confident, real content, no stock photos, fake UI/logos or invented stats, a separately composed mobile view, and a `prefers-reduced-motion` still. A centred box in a void, a small framed mock or a gradient shape fails.
- **Pick the hero family by the subject, not by habit:**
  - **Product-UI subjects** (apps, tools, platforms, CLIs, docs, dashboards): the real product doing its job in its native surface, cropped by the fold so the next row peeks. Variants: real app screen (Linear, Revolut, Monzo), glance number (Robinhood), card stack (Apple Wallet), path (Duolingo, Strava), device scene (mobile app), prompt line over the real result (AI products), ambient widget/notification (ambient products).
  - **Text/typographic-led:** display-scale headline, lead and one proof carry the fold; no visual object, no framed mock. Works for services, studios, consultancies and docs.
  - **Editorial image/typographic:** one real owned or commissioned image beside or behind a type-led composition; the image is evidence or feeling, never a stock person or decorative render.
  - **Ambient typography:** type itself is the material — extreme scale, committed ground, one tight crop or rule structure holding the viewport. No artifact.
  - **Single statement / CTA:** one short claim, one lead, one action on a committed field, for a single-purpose page, launch, waitlist or campaign. Fill it with composition and proof, not a centred box in a void.
  - **Proof-data hero:** a real number, table, dated ledger, measurement or work sample at scale and linked to its source; no product screenshot needed.
- **No product UI, no artifact.** Forcing a fake dashboard, console, terminal, browser frame or product mockup onto a services, consulting, manufacturing, open-source or other non-product site is AI slop. The hero is strong through typographic scale, composition, real evidence, a real image or one simple meaningful graphic. Conversely a product-UI subject still shows its real product, not a text substitute.
- **Native surface, not a substitute (product-UI subjects):** a terminal for a CLI, an app screen for an app, a document for a docs tool.
- **Restrained hierarchy (Cursor principle):** artifact density buys quieter type. When a product still or layered proof carries the scale, headings can sit at 26-36px instead of 72-104px; the artifact, not the headline, carries the scale. Reserve huge display type for text-led heroes and the closing CTA. Sentence case, no uppercase eyebrows, mono only for code, data and commands.
- **Static proof stills can look real without being clickable:** accurate chrome, real task/path strings, state variety and a deliberate crop read as real. Never add hover, cursor or press affordance to a still, and no dead play buttons.
- **One live artifact, only if it earns it:** at most one genuinely interactive proof per page (copyable install command, prompt line over a real result, try-the-loop). Everything else is a still; a page with no artifact that earns interaction has zero live artifacts.
- **Dated ledger over boasts:** show momentum and freshness with dated entries, named people and roles, and real sources instead of adjectives. Hover is a quiet one-step tone change on pills, rows, cards and copy boxes; dropdowns fade/slide about 250ms; no scroll reveals or looping motion when the proof is already dense.

- **Hero mark variant:** when the brand glyph is strong, put it at display scale above a centered 3-7 word display headline on a committed textured ground; keep the hero compact and, when the subject has one, let the real product scene peek at the fold (Flora Ivy). Not for every product — needs a mark worth showing.
- **Objection line under the action:** put the top switching/setup objection next to the CTA ("Use your existing Claude or ChatGPT account"), and make platform limits explicit with a quiet waitlist link ("On Windows? Join the waitlist"). This is proof, not a testimonial.
- **Prompt line (AI products):** show the user's literal ask in a prompt/input line with a caret, directly above the real result it produced ("Hey Ivy, help me make an on-brand deck in Figma"). The ask names a real task and the result is visible and editable; never a fake chat transcript. Use instead of a generic chat mockup when the product takes an instruction.
- **Generated atmosphere hero (Nolana-style):** a deep committed ground with one generated CSS/SVG/canvas background — layered luminous arc/bloom, grain, a slow horizon — behind a centered 3–7 word headline, one lead, one primary + quiet secondary. One documented `design-allow: slop/gradient`/aurora waiver, static fallback and `prefers-reduced-motion` still, no gradient text, no spinning/looping shader without a pause control. It must not compete with the CTA or hurt LCP; use as the page's single atmosphere moment, never per card.

## Device catalogue

| Device | What it is | Implement | Fallback |
|---|---|---|---|
| Full-bleed product scene | Real UI fills the fold, cropped by the edge | Real components at 100vw or 1180px, no bezel, next row visible | none needed |
| Typographic fold | Display type, rules and mono labels carry the fold with no visual object | Type scale on the grid, one committed ground, real proof line, mobile re-set rather than shrunk | static type composition |
| Owned image spread | One real image beside or behind type-led copy | `<picture>` with separate mobile crop, graded to the palette, real alt | cropped still or type-only layout |
| Dated proof ledger | Real dated entries or measurements shown as the hero proof | ruled rows with dates, names/roles, outcomes; link each figure to its source | prose list or single sourced number |
| Static proof still | Composed product window(s) or work sample that reads real but is not interactive | accurate chrome, real strings, state variety, deliberate crop; no hover or pointer cursor | live product scene |
| Scroll-pinned demo | Sticky product surface advances state per chapter | `position: sticky` plus IntersectionObserver, 4-6 states | states stacked under reduced motion or no JS |
| Oversized numeral | One number at 30-40% of viewport height | display face, one label, one unit; optional single count-up (600-800ms, once) | final value at rest |
| Try-the-loop | Visitor performs the core action once | small simulator or a real copyable command with real output | static example with same data |
| Tabbed artifact explorer | Real files, commands, outputs instead of feature cards | buttons plus panels, keyboard arrows, real excerpts | all panels readable without JS |
| Before / after | One gesture shows the change | two layers and a range input | side by side |
| Terminal run | CLI shown in its native surface | real prompt, command, output; 4-7ms per character, finish in 2-4s | final output at rest |
| Device scene (mobile apps) | One large phone, straight by default, on a flat stage, real UI inside | complete status bar, screen ends on its tab bar (never a half row), crop at copy height with a 4-6% mask fade | static screenshot |
| Source-linked proof | Every number links to its file, run or date | inline link or `data-pending` | pending marker |
| Real artifact table | Actual measurements, honest about what wasn't measured | measure / result / note columns | prose |
| Prompt line | Literal user ask with caret above the real product result | input-style line + real result panel | static ask + result |
| Integration index | Real tools grouped by job with real logos and counts | category panels + logo tiles + total ("34 connectors") | grouped text list |
| Outcome gallery | Work samples titled by the job they solved | real artifact cards with outcome captions ("From 4 designs to 20 variations") | image + outcome line |
| Mosaic assemble hero | Opening media grid choreography: media tiles arrive around the title, center image grows, motion continues on scroll | CSS grid + scroll progress/IntersectionObserver, transform/opacity only; reduced-motion static grid; mobile keeps above/below tiles and hides side tiles | static grid screenshots |
| Scroll-scrubbed media | Video/image advances with the visitor's scroll instead of autoplay | short muted `playsinline` video with poster + scroll progress mapping `currentTime`/frame index, poster under reduced motion, separate vertical crop on mobile | poster + still frames |
| Scroll-linked steps (harmonica) | Sticky media with steps that activate as it reaches each beat | sticky media + step list marked via scroll progress; all steps readable without JS | steps stacked all open |
| Category menu reveal | Full-width menu opens with preview images per category; page behind dims/blurs | button `aria-expanded` + focus-managed menu, Escape closes; meaningful images; reduced motion instant; optional, never default | simple dropdown without images |
| Generated background canvas | One live shader/CSS/SVG atmosphere behind the hero | static poster + one accent field, reduced-motion still, battery/perf budget, pause if moving over 5s | static gradient/SVG field |

Fake terminals, fake dashboards/consoles/product mockups on non-product sites, fake logo walls, invented metrics, dead play buttons, and "trusted by" strips are never devices.

## Page rhythm
- Alternate two full-bleed grounds (base and one tonal shade) down a long page; the shade spans the viewport while content stays on the grid. Never cut a shade into a card. Three or more unrelated band colours is noise.
- Section padding scales with importance (48-64px for dense proof, 80-128px for statements). Not every section gets the same value.
- Section headings at display scale above tighter padding: a huge heading over a huge empty band is still empty. Vary each section's structure because its content differs.
- Navbar sits on the page ground and aligns to the section grid; centre the links, one action on the right; no full-width border, no global scroll-progress line.
- Footer carries content: brand plus a one-sentence description, 2-4 grouped real links, a base row (copyright, licence or version). A single link is a stub.
- Disclosures (FAQ, requirements) animate height and opacity over 200-260ms with the plus/minus changing state; reduced motion keeps the native instant toggle.
- Install or signup blocks are compact (a heading, three steps, one action), not a second hero.

- **Integrations and proof sections:** index real integrations by job category with the real count, not a generic logo cloud; caption proof galleries by outcome, not feature name; FAQ discloses real requirements (chip, OS version, unsupported platforms) and offers the waitlist/support path.
- **One group hover move is allowed:** a single cluster (e.g. a fanned stack of tool tiles) may spread physically on hover (translate/rotate/margin, 300-450ms) as the page's signature moment; everything else stays a tone step, and no per-card lift/scale.
- **App landing checklist:** treat the page as App Store-published: a playable/working app preview (the real core screen or interactive demo), install path/badges or platform download, real screenshots/features from the app, requirements/availability honestly stated. Built for a mobile app, not a generic SaaS hero.
- **Optional 3D product moment:** only for spatial/3D/app-showcase subjects: one real object or product window turns with scroll or pointer (transform-only, a few degrees, settles like a real object), with `prefers-reduced-motion` static and no floating tilted screenshot collages. This is the single allowed exception to the no-parallax rule; never on text, forms or dense tables.
- **Ambient device:** for products that live on lock screen/home widget, show the widget/notification surface as the main visual (one number, one action, two-second glance) and the app screen as settings/secondary.
- **Art-directed media systems:** when the page owns imagery, make the palette/grading consistent: assign 3 colours to objects/areas across images, describe camera/lens/film or soft daylight/low contrast/fine grain when generating, keep one recognisable object consistent with a reference image, and make roughly 1 in 5 images black-and-white so a warm monotone palette does not flatten. Supply separate mobile crops/vertical cuts (`<picture>`/`<source media>`) rather than slicing a wide frame; keep 3-4 colours total; price/date/CTA stay short at the end when the imagery sells the feeling. Never use stock people/AI orbs; use user-supplied or owned assets.
- **Motion brief order:** goal → top-to-bottom layout → tokens (colour/type) → motion. One opening moment (mosaic/assemble) and at most one scroll-linked media/step moment; mobile keeps the opening but removes side tiles and uses touch drag/vertical media instead of scroll-linked sideways motion. Never hide content behind JS; `prefers-reduced-motion` gives the static composition.

## Brand opener (optional, once)
If the product has a distinctive mark, a short dark brand moment (glyph bloom or word-in, under ~1.2s) may precede the hero on first visit only; skip it on repeat visits, reduced motion, and never let it block the fold. Default is no loader.

## Load entrance (optional, one per page)
Headline words rise with a 30-40ms stagger, copy and visual follow at about 320ms, everything settled under 1.5s. Everything below the fold is at rest. If you do reveal sections on scroll, gate the hidden state on a `js` class set before paint, show everything under reduced motion, and never reveal the same group twice. Prefer no scroll reveal at all.
