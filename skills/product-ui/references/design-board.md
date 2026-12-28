# Design board and editable artifact

Replaces the old fixed five-HTML picker. One pipeline turns the brief into five
distinct art-directed examples, compares them on fixed property axes, turns the
differences into answerable questions, and lets the user mix the best properties
in a compact editable file before implementation. Use it **after** the question
gate, never instead of it: the brief carries the user's gate answers, real facts
and references.

## Commands

```bash
python3 scripts/design_board.py --schema
python3 scripts/design_board.py init brief.json --out design/
python3 scripts/design_board.py render design.json --out design/
python3 scripts/design_board.py serve design.json --out design/   # live preview + palette re-derivation
python3 scripts/design_board.py serve design.json --out design/ --site ../real-site/index.html   # also edit a local real site
python3 scripts/design_board.py apply design.json --answers answers.json --out design/
```

`init` writes `design/design.json`, five standalone frames at
`design/frames/direction-1.html` … `direction-5.html`, and a self-contained
`design/review.html` board. `design.json` is the source of truth. `apply` writes
`design/final.json`, `design/final.html` and `design/answers.normalized.json`.

## Brief shape

Required: `brand`, `main` (6-digit hex from the gate), `headline` (3-7 words),
`lead`, `primary`. Optional: `font`, `logo`, `mode`, `lang`, `secondary`,
`adjectives`, `avoid`, `references`, `differentiator`, `fiveSecond`, `facts`,
`app` (`label`, `meta`, `fields`, `action`, `altAction`, `note`), and:

- `task` — `{"type": "landing" | "app" | "component", "screens": [...], "states": [...]}`.
  Screens name blocks; additional screens may carry their own `sections` and
  `states`; states carry `id`, `label`, `title`, `body`, `action`.
- `sections` — landing blocks: `rows`, `steps`, `split`, `band`, `pricing`, `faq`, `cta`.
- `art` — optional backdrop intent: `mode` (`none`, `optional`, `scene`, `image`,
  `generate`), `layout` (`footer`, `cover`, `hero`), `asset` (local path), `prompt`,
  `focal` (`"50% 40%"`), `alt`, `scene` (`field`, `dunes`, `ridge`, `riders`, `ice`;
  legacy names remain accepted aliases). `footer` is the landing default: a
  full-bleed illustrated landscape band closes the page on the brand field;
  `cover` is a full-bleed hero backdrop with a scrim (the default for `ridge`);
  `hero` is the contained stage plate. Local assets only; remote image URLs are
  refused. With no image tool connected, a prompt resolves to the deterministic
  SVG scene fallback and the prompt stays in the artifact.

## Five axes and the property picker

Every direction records the same fixed axes: `composition`, `typography`,
`colour`, `art`, `artifact`, `density`, `motion`, `copy`. `init` seeds five
distinct directions (pairwise different on at least two axes) from the brief's
adjectives, references, avoid list, app data and art fields; an agent can refine
`design.json` and re-run `render` for more specific art direction.

`compare_directions()` computes the axes where the five disagree, keeps up to
five high-impact questions with every option mapped back to its source
direction(s), and marks a recommendation from the brief fit. The board shows the
comparison, all property questions, a base-direction select and a per-axis source
select. Selecting a base fills every axis; overriding an axis takes that property
from another direction. Closing the five candidates shows the primary screen at
1440×900 and 390×844 plus one secondary section or state.

`resolve_selection()` applies `selection` (`base` plus optional `axes` source
ids) and `edits` (copy, main colour/mode/field/accent weight/tonal, font, density,
radius, art mode/scene/layout/focal/asset/alt/prompt), then runs the coherence
pass: unsupported fonts/colours/modes/layouts, bad copy lengths, missing local
art, and an `artifact-stage` composition without an artifact become explicit
conflicts/questions instead of silent fixes. All generated tokens still come
from `palette.py`. Conflicts are shown in the board status; adjust the
pick/override and refresh or re-apply (one extra round), and `apply` exits 2
without writing a final artifact if anything remains unresolved. Additional
`task.screens` entries may carry their own `sections` and `states`; `apply`
expands and renders every screen, section and state, not only the first.

## Local board

`review.html` is a three-pane Figma-like editor (embedded JSON, no remote
scripts) that fills the viewport (`100vw × 100vh` with outer padding): a
layers panel on the left, one large live canvas in the middle, and a persistent
properties inspector on the right that scrolls independently. The top bar keeps
all **five examples** as direction tabs (one active example at a time),
**Compare & mix** (five-axis comparison, base/per-axis picks and property
questions), **Refresh preview** and **Export answers.json**. The canvas toolbar
adds **Full page** (re-render the whole expanded task instead of just the lean
frame) and, when a local site is supplied, **Live site**.

Canvas editing is selection-first like a design tool:

- the left **Layers** panel lists Headline, Lead, Primary action, Secondary
  action, Card / form, Background art and Global style (layers not present in
  the active example hide automatically); hovering a component in the canvas
  shows its outline, clicking selects it with corner handles and a label, and
  anchor links are intercepted so selection never navigates away;
- the right inspector shows the selected layer's **Text content** fields and an
  appearance group: headline size/weight/line-height/tracking/tone; lead
  size/weight/line-height/tone; primary and secondary tone, background, border
  width (`none|thin|medium|thick`), border colour, corner radius, weight; Card /
  form radius, border width/colour, background and padding; background art
  controls (mode, scene, footer/cover/hero placement, focal crop, local asset,
  alt, prompt);
- the inspector always carries **Global variables** below the layer group:
  colour mode, main hex, palette mode, font, density, field ground, accent
  weight, display style, alignment and a 0–28px corner-radius slider that
  updates every global token, while element controls override only the selected
  layer; changes apply immediately;
- every inspector `input` updates the preview live and debounces a full
  `/api/preview` render (140 ms), so typing slides/selects/colour changes trigger
  hot reload without pressing **Refresh preview**; the server polls `design.json`
  through `/api/state` and reloads the editor when the source file changes;
- element overrides are stored in `edits.styles`, global radius in
  `edits.radius_px` (the preset string `radius: "tight" | "soft" | "round"` is
  still accepted), and colour/typography design controls in `edits.colour`
  (`field`, `accentWeight`) and `edits.typography` (`display`, `align`);
  `apply` preserves them in the final artifact;
- export works offline, live re-render needs `serve`.

For live rendering, run the local editor server:

```bash
python3 scripts/design_board.py serve design.json --out design/
```

The server delegates `/api/palette` and re-render to `palette.py` and renders
`preview.html` for the current mix; nothing in the board reimplements palette
logic. Without the server, export `answers.json` and run `apply`.

### Real-site preview and editing

Pass a local static site file or directory with `--site`:

```bash
python3 scripts/design_board.py serve design.json --out design/ --site ../my-site/index.html
```

`/review.html` then exposes a **Live site** button next to the five generated
examples. The site is served same-origin under `/site/` so the board can select
any visible heading, paragraph, link, button, form control, image or block:
hover outlines it, click selects it with corner handles, and the inspector's
**Real site element** group edits text, font size, weight, text colour,
background, border width/colour, corner radius and padding live. The Layers
panel lists detected elements for keyboard/pointer selection without clicking
inside the frame. **Export answers.json** becomes **Export edited HTML**, which
downloads the serialized modified page as `site-edited.html`; source files stay
untouched. `serve` polls the site file mtime and hot-reloads the iframe when it
changes; invalid `design.json` edits report a 409 status instead of breaking
the preview. Remote cross-origin URLs are not editable (browser same-origin
rules); point `--site` at a local file or a local directory containing
`index.html`.

Example `answers.json`:

```json
{
  "selection": {
    "base": "direction-2",
    "axes": {"composition": "direction-4", "typography": "direction-1"}
  },
  "edits": {
    "copy": {"primary": "Start free"},
    "colour": {"main": "#0A5CFF", "mode": "light", "tonal": false, "field": "tone-light", "accentWeight": "strong"},
    "typography": {"font": "Manrope", "display": "open", "align": "left"},
    "density": "compact",
    "radius_px": 20,
    "styles": {
      "headline": {"size": "xl", "weight": "bold", "tone": "main"},
      "primary": {"tone": "main", "background": "ink", "borderWidth": "medium", "borderColor": "main", "radius": "pill"},
      "artifact": {"radius": "round", "borderWidth": "thin", "borderColor": "main", "background": "surface", "padding": "airy"}
    }
  }
}
```

## Full-task artifact and handoff

After answers resolve without conflicts, `apply` expands the chosen direction to
the whole task: every brief section for a landing (plus footer), the primary app
screen and every app state for an app/component task. `final.html` is a rendered
pre-implementation artifact, not production code; `final.json` records the
selection, edits and resolved values. Record the chosen direction, edits and why
in `STYLE.md` (existing `Variants`/`Decisions log` block); do not create a second
`DESIGN.md`. Then implement with `BUILD.md` (single-file HTML fast path or the
Tailwind v4 stack profile in `references/stacks.md`).

## Verify before showing

```bash
python3 scripts/design_lint.py design/ --strict
bun scripts/check.mjs design/frames/direction-1.html --scheme light --out /tmp/v1
bun scripts/check.mjs design/review.html --scheme light --out /tmp/board
# With --site running, the real-site flow and live-edit flow:
bun scripts/check.mjs --url http://127.0.0.1:8765/review.html --flows fixtures/flows/board-live-edit.json
bun scripts/check.mjs --url http://127.0.0.1:8765/review.html --flows fixtures/flows/board-site-edit.json
```

Inspect the 1440×900 and 390×844 PNGs; fix the brief or `design.json`, recompile,
and never paste the five candidates as shipped page templates. Optional art
backdrops follow `references/art-backdrops.md`; no remote image URLs, no external
canvas service (Raylight is not part of this skill). When testing on a real
site, the board edits only the live iframe DOM and exports `site-edited.html`;
commit or apply that patch through the site's own stack and verification.
