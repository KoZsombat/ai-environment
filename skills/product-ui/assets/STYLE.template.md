# Style profile

## Product
- What it is, who uses it, device and frequency:
- Primary job (verb + object), and the success signal:
- Conversion goal (primary conversion action asked in the gate: star on GitHub, install, sign up, buy, book a demo):
- Platform and first viewport:
- Flow spec (multi-screen only): entry → steps → per-step states → failure/exit → handoff/notification → return → first-session value and activation (core output in place + first observable value event)
- Category trust conventions (2–3 buyer-expected proof/imagery cues; each present or deliberately replaced with reason):
- Product stance (opinionated defaults we hold, genre lens, saturation gap): 
- Differentiator / one idea (only fits this subject):
- Visitor 5-second job (see/do):
- Genre (internal lens, quiet/character/atmosphere/data/loud) + what the character/material is: 
- Retention stance (from gate/brief): none | habit | social | combined — none is the default for marketing pages, quiet work tools, utilities, one-off flows and admin tools; record habit, social or combined only when the brief/gate asks.
- Retention details (only if the stance is habit/social/combined; otherwise "not applicable"): streak style (none / heatmap / streak with pause-rest-freeze), notification stance (opt-in when set), community cohort + opt-in:
- Natural return moment (required for habit/social/combined; optional for none): where users already show up on their own, or the recurring real-world trigger and its timing:
- Payoff moment (highest-value delivery screen/object, framed as the real artifact) and its peak-end ending:

## Stack
- Framework / language:
- Styling system and token format:
- Existing components to reuse:
- Dark/light mechanism:
- Verify command:
- Target devices and font scale:
- Figma source (file/frame URL and connected tool, or "unavailable — design board used"):

## Adoption (existing site)
- Existing system summary (self-hosted? / a live page, framework, routing, token source, components, theme switch):
- Must not change (routes, tokens, accessible names, copy voice, data contracts):
- Baseline report: design_lint --report baseline.json (0 new failures on update)

## Style source
- Style answer (verbatim adjectives, avoids, likes):
- Derived style values (type voice / shape / surfaces / density / motion / colour use):
- Visual direction (3 adjectives + one repeated mechanism from the direction board):
- Primary reference style (ONE) and the mechanism taken from it:
- Other references researched and discarded:
- Loves (verbatim):
- Hates (verbatim):
- Conflicts and which side won:

## Composition plan (required before tokens/markup; compose from the brief, never copy an exemplar)
- Hero family (product-first / split / centered launch / editorial / instrument / catalog-index) and why:
- Argument order (real content objects, not a default template):
- Section rhythm (at least three distinct layouts on a marketing page):
- Shell decisions (nav, alignment, density, proof device, footer, fold):
- Signature move (unique to this subject):
- Content object → layout (one real quote/value/number/attribute used as a layout element, not only a card):
- Differences from closest exemplar (if 3+ fields matched, change at least two):

## Tokens
- Main colour (user's pick): (run `python scripts/palette.py --main <hex>`)
- Derived: accent (hue - 137.5° or tonal same-hue), tone-light, tone-dark (script output)
- Colour mode: golden-angle | tonal (tonal when an existing brand hue is kept; see `references/premium.md` §5)
- Secondary colour role (where the golden-angle accent appears with real area: hero atmosphere/arc, secondary surface band, product/illustration colour, one named emphasis):
- Brand mark (concept, background, colour roles, checker/proof path):
- Type: families / roles / weights:
- Size preference: compact | comfortable | large
- Mode: light | dark | system (and whether the other must exist)

## Style lock
| Scale | Values |
|---|---|
| Spacing | 0, 4, 8, 12, 16, 24, 32, 48 |
| Type | five UI sizes + up to three display sizes: |
| Weights | 400, 500, 600 |
| Radius (max four) | |
| Elevation (border vs ring vs shadow) | |
| Motion (durations, easing, what never animates) | |

## Overrides of house defaults (each with a reason)
allow: 
- 

## Decisions log
| Decision | Options (recommended marked) | Tradeoffs (UX / risk / cost / technical) | Stakes (decide carefully / clear answer / low-stakes) | Chosen | Why others lost |
|---|---|---|---|---|---|
| | | | | | |

## Open decisions
- none (or list each open decision, its owner and what it blocks):

## Terms
- Domain glossary: term — one-line meaning (or "not applicable"):

## Signature move
- One sentence, and where it appears:

## Voice
- Tone words, banned words, naming of actions:

## Real content available
### Real facts (mine the whole source: page, footer, about, metadata, repo docs)
| Fact | Source (page/file) | Where it lands |
|---|---|---|
| | | |

- Copy, data shapes, amounts, images:
- Copy contract: use only the facts above; no invented reviews, statistics or awards. Ask once for a missing fact, or mark it pending/remove it.
