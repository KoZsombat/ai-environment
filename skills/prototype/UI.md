# UI prototype

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/prototype/UI.md), MIT. Changes: framework-neutral, no component-library assumptions.

Generate **3 radically different UI variations** on one route, switchable from a floating bottom bar. The user flips between them in the browser, picks one or steals parts, then the rest is deleted.

If the question is about logic or state, use [LOGIC.md](LOGIC.md).

## Prefer an existing page

A variant is easier to judge when it sits inside the real app: real header, real sidebar, real data, real density. Default to rendering variants **on the existing page**, gated by a `?variant=` URL search parameter. Keep all existing data fetching, params and auth; swap only the rendered subtree.

Use a new throwaway route only when the thing genuinely has no existing home. Follow the project's routing convention; do not invent a new top-level structure. Put `prototype` in the path or filename.

## Process

### 1. State the question and pick N

Default to 3 variants. More than 5 stops being radically different and becomes noise.

Write the plan in one line at the prototype location: "Three variants of the settings page, switchable via `?variant=`, on the existing route."

### 2. Generate variants

Each variant must be **structurally different**: layout, information hierarchy, primary affordance. Not just different colours. If two drafts look alike, redo one with an explicit "do not use a card grid" instruction.

Use the project's existing components, styling system, spacing and data. Give each variant a clear exported name: `VariantA`, `VariantB`, `VariantC`.

### 3. Wire the switch

```text
variant = search_param("variant") or "A"
render:
  if variant == "A": <VariantA data>
  if variant == "B": <VariantB data>
  if variant == "C": <VariantC data>
  <PrototypeSwitcher variants=["A","B","C"] current=variant>
```

For an existing page, keep the data fetching above the switch; only the subtree changes.

### 4. Floating switcher

A fixed bar at the bottom centre:

- left arrow: previous variant, wrapping
- label: current variant key and exported name
- right arrow: next variant, wrapping

Clicking an arrow updates the URL search param so the variant is shareable and survives reload. Left and right arrow keys also cycle, unless an input, textarea or editable element is focused. Make the bar visually distinct from the page. Hide it in production builds.

Put the switcher in one shared component.

### 5. Hand it over

Surface the URL and the variant keys. The useful feedback is usually "the header from B with the sidebar from C", which is the design the user wants.

### 6. Capture and clean up

Record which variant won and why. Fold the winner into the real code. Remove the losing variants and the switcher from the main branch. Keep the full set on a throwaway branch only if it is useful as a primary source.

## Anti-patterns

- Variants that differ only in colour or copy.
- Sharing a whole layout between variants. A shared header is fine; a shared layout defeats the point.
- Wiring variants to real mutations. Read-only, or point at a stub.
- Promoting prototype code directly to production. Rewrite it under review.
- Leaving the switcher in the main branch.
