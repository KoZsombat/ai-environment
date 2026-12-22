# AI startup sites: what the YC AI directory gets right

Sampled benchmark for marketing surfaces in AI startups. Use it for mechanism and judgement, not as a canon or a template.

## Source and method

- Directory: `https://www.ycombinator.com/companies/industry/ai`, first 50 entries, fetched 16 December 2026. The list rotates and expands, so this is a snapshot, not a fixed ranking.
- 44 of the 50 sites were reachable and saved as HTML; 9 were captured at 1440x900 and reviewed visually: ProtoFlow AI, Foreshadow Industries, Gather, Ample Computer, Ordo Labs, Hyperbench, Plover Labs, Trepo, Fleety. Token notes below come from those screenshots (pixel samples, 1440x900) and the saved markup (inline CSS, theme-color, radius declarations).
- The saved folder holds 46 HTML files (44 reachable sites plus a couple of extra pages). 5 had no static H1, and several were JS-rendered, so statistics are "what the saved HTML declares", not a full DOM audit.
- Never copy any of their logos, photos, illustrations, video, copy, or proprietary fonts. Extract the moves.

## What repeats across the good ones

1. **A committed ground, not a default white canvas.** Every reviewed hero owns the viewport with one field: tinted neutral (Gather `#fcfbf8`, Ample `#F3F3F0`), near-black (Hyperbench `#151412`, Foreshadow ~`#101011`), a dark image panel (Ordo theme `#151D28`), or an edge-to-edge video/photo/illustration (ProtoFlow, Plover, Fleety, Trepo's white field with a large photo). The rest of the page can stay neutral; the hero does not look like an unstyled body.
2. **A short, confident display headline.** Across the 39 saved H1s of 1-14 words the median is 6 words, and 23 of 39 run 3-7. In the reviewed set: "Launch anything" (2), "AI PCB design for engineers." (5), "Buyer Intelligence In. Pipeline Out." (5), "Bring AI into your lab." (5), "Hardware and software. Developed together." (5), "Earned autonomy for AI agents." (5), "The Operating System For the Trades" (7). Sentence case or title case, no question-mark slogan, no paragraph headline.
3. **One primary action, at most one quiet secondary.** ProtoFlow: solid "Get for Mac" + outline "Enterprise". Plover: solid white "LEARN MORE" + outline "CONTACT". Ordo / Trepo / Fleety / Gather: one button. Ample's two dark pills are two integration channels for the same action, with "Sign up · Log in" as quiet text. Hyperbench's only CTA is the small "Join beta →". Foreshadow has none because there is nothing to sign up for.
4. **A real anchor in the first viewport — product, photo, video, or illustration.** Hyperbench shows the product UI and launch film starting at the fold; Gather shows the prompt input in the hero; ProtoFlow runs a full-bleed industrial robot video; Ordo uses a photographic lab scene; Plover uses a coastal film still; Trepo photographs the physical device in a hand; Fleety commissions an illustration of the customer's neighbourhood. Ample is the one typographic hero, and it immediately fills the fold with pastel story cards, so the viewport never reads as an empty slide.
5. **Minimal nav, one control at the end.** Logo left, 3-6 text links, optionally a sign-in text link, then one rounded CTA (Gather, Ample, Ordo, Trepo, Fleety) or none (Plover has 3 uppercase links; Stealth page has no nav). No mega-menus above the fold, no search bar, no login wall.
6. **Neutral-first colour with at most one UI accent.** Accent is reserved for the primary action, a logo mark, or a tiny badge: ProtoFlow blue (`#2f4da7` sampled, navy `#2848a0` cluster), Trepo yellow (`#f8d848`), Hyperbench lime (`#c0d078`), Fleety green (`#168A37` theme). Gather, Ordo, Plover and Foreshadow add no chromatic UI accent above the fold; photography or a single amber dot does the colour work. Logo walls are monochrome (ProtoFlow's Honda, ABB, Philips, Motorola row; Fleety's strip at the fold; Hyperbench's "ANDRUIL, OpenAI" marks).
7. **Soft panels and pills inside a restrained system.** Marketing surfaces use pills (999px declared on Gather, Ample, Trepo, Plover) and one panel radius ladder around 16-28px (Gather 16px; Trepo 28/24/16px; Ample 28px + 99px pills; Ordo's image panel ~20px radius on an 8px white margin, measured from the screenshot). Pills are for CTAs and toggles; photography and product panels get the larger radii.
8. **Proof is placed once, at the fold, as a real row.** "Used by engineers at 500+ companies" over real logos (ProtoFlow); "Trusted by 20,000+ Engineers" chip; "Backed by Y Combinator" chips (Ample, Fleety, Hyperbench, ProtoFlow); portrait buyers around the prompt (Gather). No star-rating carousels, no invented percentages, no walls of testimonial cards above the fold.
9. **Sections below the fold change structure with the content.** Ample moves from a centred headline to a left-aligned statement plus three pastel cards (`#f6e7b2`, `#d8d1ef`, `#cfe0e8`, sampled). Gather's floating portraits give way to the prompt box. Hyperbench turns the film and UI into a framed crop. Trepo drops the display headline and lets the photo and yellow pill lead. No page repeats five identical feature cards.
10. **Type is a grotesque with weight, not a default 400 body paragraph.** Inter is the most declared family in the saved markup, but the reviewed heroes use very large, tight, heavy display weights with a small muted lead beneath: "Launch anything" fills nearly the whole content width at Ample, "Buyer Intelligence In. Pipeline Out." runs two centred lines at ~5x body size at Gather. Foreshadow pairs Archivo with JetBrains Mono (declared) for a technical stealth wordmark. No serif displays appeared in the reviewed set.

## Site teardowns

Nine screenshots at 1440x900. Hex values are from pixel samples or declared theme-color unless marked; radii are from inline CSS declarations or measured from the screenshot.

### ProtoFlow AI — protoflow.ai
- **Hero:** full-bleed video of a yellow industrial robot arm, darkened; copy is left-aligned over the video, not centred. Headline "AI PCB design for engineers." (5 words).
- **Ground:** video with dark chrome; theme-color `#000000`, dominant dark tones `#14161b`-`#31322e`.
- **Type:** white neo-grotesque display, tight, with a small two-line lead and glass value chips ("Backed by Y Combinator", "Trusted by 20,000+ Engineers").
- **Colour:** one saturated blue primary (`#2f4da7` sampled); the yellow arm belongs to the footage, not the UI.
- **Shape:** pill/rounded buttons; "Get for Mac" solid blue with Apple icon, "Enterprise" outline; white pill "Download free" in nav.
- **Proof device:** "Used by engineers at 500+ companies, including" plus monochrome logo row at the fold; cookie card bottom-left.
- **Takeaway:** use footage of the real industrial context as the hero field, keep the UI to one accent, and let the logo row sit at the bottom edge of the film.

### Foreshadow Industries — foreshadow-industries.ai
- **Hero:** pre-launch stealth page; no product, no nav, no CTA. A giant two-line wordmark "FORESHADOW / INDUSTRIES" centred on a near-black field.
- **Ground:** near-black (`#101011` dominant), flat.
- **Type:** expanded uppercase wordmark with wide tracking; Archivo + JetBrains Mono declared; tiny letterspaced mono "● IN STEALTH" and an email line.
- **Colour:** monochrome plus one amber dot (`#c09858` sampled).
- **Shape:** no panels, no pills; corner crop marks as the only graphic device.
- **Takeaway:** when there is nothing to show yet, commit to one typographic move and one small signal instead of faking a product screenshot.

### Gather — gatherhq.com
- **Hero:** centred 5-word headline "Buyer Intelligence In. Pipeline Out." in two lines over `#fcfbf8`; small uppercase eyebrow with ochre dot; two-line lead; pill toggle "For GTM teams / For agents"; the actual product is the prompt box "What would you like to know about your buyers?" with an arrow submit button.
- **Ground:** warm off-white `#fcfbf8` (theme-color and sampled), white panel surfaces.
- **Type:** tight black grotesque display, Inter declared; warm portrait photography supplies the only strong colour (browns `#805840`, `#655a52`).
- **Colour:** no chromatic UI accent; neutral ink `#252620` on the "Book a Demo" button and cookie modal.
- **Shape:** 999px pills (declared) for toggle and chat control; 16px panel radius (declared) for the prompt box; hairline borders.
- **Imagery:** eight floating rectangular portraits arranged in a loose ellipse around the box; they are customer/buyer faces, not device mockups.
- **Takeaway:** for an AI product, the first viewport can show the input box and the people it studies; the demo is the UI, not a diagram.

### Ample Computer — ample.computer
- **Hero:** centred "Launch anything" (2 words), enormous and tight; "Backed by Y Combinator" above; one line lead; two dark pills "Add to Claude" and "Add to ChatGPT"; quiet "Sign up · Log in" underneath.
- **Ground:** `#F3F3F0` (theme-color), dominant 82% of the screenshot; ink `#1e1e1c`.
- **Type:** heavy grotesque display close to 150px, lighter grey lead; second statement below fold "From bake sales to messaging apps. No setup needed." in the same family.
- **Colour:** near-monochrome above the fold; colour appears in three pastel cards below (`#f6e7b2`, `#d8d1ef`, `#cfe0e8`, sampled) and a tiny orange YC mark.
- **Shape:** pill wordmark and dark pill CTAs, `99px` declared; cards around `28px` declared.
- **Below fold:** real user-story cards with concrete results (bakery sold out, dating-app operator, George replaced at work) — not generic feature icons.
- **Takeaway:** when the product runs inside other tools, let brutal type carry the hero and let the output cards immediately answer "what does this make?".

### Ordo Labs — ordolabs.ai
- **Hero:** white page with an 8px margin around a nearly full-viewport (~797px tall) rounded photo panel of lab equipment in navy tones; copy is centred inside the panel: "Bring AI into your lab." (5 words), one lead line, white pill "Request a demo on your data". Navigation and white wordmark sit on top of the image.
- **Ground:** image-dominant `#203848`/`#2a3e50` inside a white surround; theme-color `#151D28`.
- **Type:** white bold sans headline, small white subline; wordmark and nav white over image.
- **Colour:** navy photography is the field; white pill is the only UI emphasis, no separate accent.
- **Shape:** panel radius about 20px (measured corner), inset 8px; white pill CTA; nav links plain white.
- **Takeaway:** a single rounded dark image panel framed by white makes the hero feel like one product card instead of a full-bleed banner.

### Hyperbench — hyperbench.ai
- **Hero:** ground `#151412`, small lime stacked-bar mark top centre; centred two-line headline "Hardware and software. Developed together." (5 words), muted lead, small YC-backed chip and thin proof marks ("ANDRUIL", "OpenAI"); below the text, a real product UI screenshot and a film card begin inside the fold.
- **Ground:** near-black warm `#151412` (theme and dominant 66%), secondary `#211d1a`.
- **Type:** white grotesque display, grey-lead, generous line-length control; small all-caps proof marks.
- **Colour:** lime `#c0d078` sampled only in the mark; everything else neutral.
- **Shape:** no filled CTA; "Join beta →" is a small text action; media panels are quiet rounded rectangles.
- **Nav:** Product, Research, Company — three links, no button.
- **Takeaway:** the fold can be the headline plus the media that proves it; a single lime glyph is enough brand colour on a dark ground.

### Plover Labs — ploverlabs.ai
- **Hero:** full-bleed aerial coastal photograph in slate blue-grey; wordmark "PLOVER LABS_" sits left-centre in white; the copy block sits right of centre: "Earned autonomy for AI agents." (5 words), one lead, solid white pill "LEARN MORE" + outline pill "CONTACT". Three uppercase nav links at top right.
- **Ground:** photograph full bleed (`#506880`, `#4b627c` dominant); theme-color `#FAF9F5` belongs to the site chrome, not the hero.
- **Type:** white geometric sans, medium display weight, short supported lead; uppercase small nav.
- **Colour:** no UI accent; white type and pills against the photograph.
- **Shape:** 999px pills (declared); no panels above the fold.
- **Imagery:** atmospheric real photograph (landscape/coast) chosen for mood, not product UI.
- **Takeaway:** break the centred stack — anchor the mark left and the message plus two pills right — over one committed photographic ground.

### Trepo — hellotrepo.com
- **Hero:** white page; a real photograph of a hand holding the round Trepo device on a kitchen counter fills a large rounded frame in the first viewport; no display headline above the fold. Yellow pill "See how it works" sits under the photo. Header has the dark green TREPO wordmark, four links, and a yellow pill "Get Trepo · $99"; a thin announcement bar runs above.
- **Ground:** white `#ffffff` (dominant 57%); theme-color `#1A433C` dark green; photo supplies the rest.
- **Type:** wide-tracked geometric wordmark, small nav, product UI inside the photo carries the message ("Kale smoothie", "Start Cooking").
- **Colour:** one accent yellow `#f8d848` sampled, reused for both pills; dark green ink.
- **Shape:** pills (13×999px declared) and panels 28px/24px/16px declared; the photo frame is the 28px element.
- **Proof device:** the device itself and its screen in hand are the proof; no logo row above the fold.
- **Takeaway:** when the product is physical, photograph it in use as the hero and repeat one accent pill at each decision point, even without a headline above the fold.

### Fleety — usefleety.com
- **Hero:** full-bleed illustration of a tree-lined residential street under a mint sky; white floating nav bar with logo tile, Products, Why Fleety, and dark pill "Book a Demo"; centred dark-green headline "The Operating System For the Trades" (7 words) with a YC badge above, one subline, dark pill "Book a Demo". Customer logo strip sits at the fold.
- **Ground:** mint/sage illustration (`#c9eadc`, `#bfe6d7` dominant), not a flat colour; white nav.
- **Type:** dark green display sans in two lines, smaller dark subline; uppercase-ish logo mark.
- **Colour:** theme green `#168A37`; the illustration supplies the palette; CTA is dark neutral, not green.
- **Shape:** pill CTA and white rounded nav bar; mostly organic illustration shapes; `--radius-fleety-panel` and 4-6px small radii declared.
- **Imagery:** commissioned illustration of the customer's actual world (homes, service vans, trees) rather than abstract 3D blobs.
- **Takeaway:** an illustrated customer scene can replace product UI when the headline names the category plainly and there is a real logo strip at the fold.

## Outliers worth noting

- Foreshadow proves the "one committed move" rule for stealth pages and nothing else.
- Gather and Plover prove the stack does not have to be centred: left/right copy over a photo, or copy in the right column, both work when the alignment is deliberate.
- Ample and Trepo show that a strong hero does not require a product screenshot inside the first pixel: giant type plus story cards, or a product photo plus a pill, each carries the fold.
- Hyperbench, Gather and Ordo prove that real UI or a real scene beats abstract gradients every time.

## Headline moves observed (write your own)

The reviewed heroes use six repeatable syntactic moves, not clever wordplay:

- **Literal category + user:** "AI PCB design for engineers." (ProtoFlow) — says what it is and who it is for in five words.
- **Imperative verb + object:** "Launch anything" (Ample), "Bring AI into your lab." (Ordo) — starts with the user's action.
- **Input → output:** "Buyer Intelligence In. Pipeline Out." (Gather) — two short clauses and periods; works because the product is a pipeline.
- **Two-part declarative:** "Hardware and software. Developed together." (Hyperbench) — product thesis in two sentences.
- **Category redefinition:** "The Operating System For the Trades" (Fleety) — borrows a known category frame and swaps the audience.
- **Concept phrase:** "Earned autonomy for AI agents." (Plover) — names the mechanism the buyer wants, then the beneficiary.
- **Negate the switching cost:** "Your tools, not a new one" (Flora Ivy) — removes the fear of adopting another tool/account; pair with an objection line under the CTA.

Patterns that do not appear in the reviewed set: question headlines ("Ready to…?"), "the future of X", "X reimagined", exclamation marks, or headlines longer than a line and a half at 1440.

## Quick comparison of the nine

| Site | Ground | UI accent | Radius signal | First-viewport anchor | Primary CTA form |
|---|---|---|---|---|---|
| ProtoFlow | robot video, dark chrome | blue `#2f4da7` | pill + rounded rect | video + logo row | solid blue + outline secondary |
| Foreshadow | near-black `#101011` | amber dot | none | typographic wordmark | none (email only) |
| Gather | cream `#fcfbf8` | none (portraits warm) | 999px pill, 16px panel | prompt box + portraits | dark rounded rect in nav |
| Ample | `#F3F3F0` | pastel cards below fold | 99px pill, 28px card | giant type + pastel cards | two dark pills (one action) |
| Ordo | navy image panel `#203848` | none (white pill) | ~20px panel | rounded lab photo panel | white pill on image |
| Hyperbench | `#151412` | lime `#c0d078` | subtle rounded media | product UI + film card | text link "Join beta →" |
| Plover | slate coastal photo | none | 999px pills | full-bleed photo | white pill + outline |
| Trepo | white `#ffffff` | yellow `#f8d848` | 999px, 28/24/16px | product photo in hand | yellow pill |
| Fleety | mint illustration `#c9eadc` | green (theme) | pill CTA, white nav bar | customer-world illustration | dark pill |

## How to apply, by surface

### Marketing hero
- **Do:** pick one of four grounds — tinted neutral (`#fcfbf8`, `#F3F3F0`), near-black (`#151412`), a dark image panel with ~20px radius on a white margin, or a full-bleed photo/video/illustration. Write a 2-7 word headline, one lead sentence, one primary pill/rounded CTA, at most one secondary, one proof line with real marks. Put a real anchor (product input/UI, product photo, or customer-world illustration) in the first viewport or immediately at the fold. Nav: wordmark + 3-6 links + one CTA.
- **Don't:** copy the portrait constellation, the robot footage, the coastal photo, the Trepo device photo, or the Fleety illustration. Don't invent "trusted by" logos or counts. Don't use five centred sections; don't add a second accent hue; don't hide the product behind an abstract gradient.

### Product proof
- **Do:** show the real input/output surface (Gather's prompt box, Hyperbench's UI + film, Ordo's lab photo) at real scale with plausible content; frame it in one soft panel with a 16-28px radius and a hairline or tone step; keep chrome neutral and let one accent mark the action. Use a single proof row at the fold.
- **Don't:** recreate fake browser or terminal chrome, invented benchmark bars, or empty dashboard mocks. Don't stack cards behind cards to fake depth; don't add a third CTA.

### Pricing and CTA
- **Do:** repeat the same primary label and pill/radius across nav and hero ("Book a Demo" at Gather and Fleety; "Get Trepo · $99" at Trepo; "Request a demo on your data" at Ordo). One solid primary, one outline/ghost secondary at most (ProtoFlow, Plover). Use a text link for the low-commitment path (Hyperbench "Join beta →"). Answer the top objection next to the action ("Use your existing Claude or ChatGPT account") and give unsupported platforms a quiet waitlist path ("On Windows? Join the waitlist").
- **Don't:** copy their exact button copy or word order. Don't place three competing CTAs; don't colour secondary buttons with the accent.

### App screens
- **Do:** carry over only the learnable substrate: neutral-first palette with one accent, consistent pill/panel radius family, heavy tight display type for marketing while keeping app body text at UI sizes (13-14px) and light, hairline structure. Build states (empty, loading, error, success) with real data; the marketing sites never show fake numbers, so the product shouldn't either.
- **Don't:** import 120px display headlines into the app shell; don't use marketing photography as decoration in dense work surfaces; don't copy a site's exact palette, type, or layout — derive your own tokens from your own brand colour.

### Common failure modes to check against

- **Default white hero with a 400-weight line of Inter and a purple gradient blob** — none of the reviewed heroes rely on this. Replace with a chosen ground and one real anchor.
- **Proof theatre:** invented percentages, fake logo rows, testimonial walls above the fold. The reviewed set either has real marks at the fold or no marks at all.
- **Accent sprawl:** green for the logo, purple for a feature, orange for a badge. Every reviewed site spends colour in one place; the rest is neutral or photograph.
- **Every section the same card grid.** Below the fold, layouts change with the content: pastel story cards, prompt box, photo frame, media crop.
- **Small centred text blocks over full-bleed media.** Either commit to left/right placement in a grid (ProtoFlow, Plover) or put the copy inside a defined panel (Ordo); do not float a tiny paragraph in the middle of a photo.
- **Oversized nav.** Above the fold the reviewed navs stay at 3-6 links plus one CTA; put the rest below or in a menu.
- **Copying instead of translating.** Swapping your logo into a Gather-style portrait constellation or a Trepo-style device photo is still copying their design. Take the mechanism (show the input surface, show the object in use) and build it from your own assets.

### Pre-flight checklist for an AI startup page

- [ ] One committed ground chosen (tinted neutral, near-black, rounded dark image panel, or edge-to-edge real media), not a default white page.
- [ ] Display headline 2-7 words (hard cap about 10), one lead sentence, no banned headline formulas.
- [ ] One primary CTA as a pill or rounded rect, at most one outline/ghost secondary, same label repeated through the page.
- [ ] Real anchor in the first viewport: live product UI, real photo, real footage, or a commissioned illustration of the customer's world.
- [ ] Minimal nav: wordmark, 3-6 links, one CTA at most.
- [ ] One accent hue used for action/selection only; the rest neutral; colour otherwise comes from real imagery.
- [ ] One proof row with real or clearly marked placeholder logos; no invented numbers.
- [ ] Radius family at most four tokens (pill + 16-28px panels + control radius + 0).
- [ ] Sections below the fold each change layout to fit their content; no repeating identical card rows.
- [ ] No copied logos, photos, video, illustration, copy, or proprietary font; page would still read as yours with the brand name swapped.

### Sources used
ProtoFlow AI (protoflow.ai), Foreshadow Industries (foreshadow-industries.ai), Gather (gatherhq.com), Ample Computer (ample.computer), Ordo Labs (ordolabs.ai), Hyperbench (hyperbench.ai), Plover Labs (ploverlabs.ai), Trepo (hellotrepo.com), Fleety (usefleety.com). Sampled from the YC AI company directory, 16 December 2026.
