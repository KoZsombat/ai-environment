# Stacks: Tailwind v4, components and edit routing

One token contract, one component/state contract, verified for single-file HTML
and for the Tailwind v4 fixture. Component-framework projects get edit routing
and URL verification, not a bundled framework runtime.

## Scope matrix

| Surface | Status | Evidence / path |
|---|---|---|
| Single-file HTML/CSS/JS | Verified | `design_lint.py`, `check.mjs`, `palette.py`, `scaffold.py --verify`, `design_board.py` |
| Tailwind v4 plain multi-file fixture | Verified | `fixtures/stacks/tailwind4/` + pinned CLI build, `design_lint.py`, `check.mjs` + flow |
| Existing component-framework project (React, Next.js App Router, Astro, Svelte, Vue) | Edit routing + project checks + `check.mjs --url` | no framework-specific runtime or fixture; no verified framework parity claim |
| Existing plain-HTML project | Edit routing in its own files + `design_lint.py` + `check.mjs` | no conversion to a framework |
| Tailwind v3, React Native, Jetpack Compose, SwiftUI, Flutter | Guidance-only (non-goals this pass) | not covered by the verified fixture |

## Tailwind v4 token layer

`palette.py` remains the only palette source. `palette.py --tailwind` emits the Tailwind v4 `@theme inline` bridge over the live CSS variables; generate both the variables and the bridge together, and import both (tokens first) after Tailwind's import:

```bash
python3 scripts/palette.py --main "#0A5CFF" > src/palette-tokens.css
python3 scripts/palette.py --main "#0A5CFF" --tailwind > src/palette-theme.css
```

The bridge maps every palette role to the live CSS variable, so utilities such
as `bg-main`, `text-text`, `text-text-muted`, `bg-surface`, `border-border`,
`border-border-strong`, `bg-accent-subtle` change with the theme and never
duplicate hex values:

```css
@theme inline {
  --color-bg: var(--bg);
  --color-main: var(--main);
  --color-on-main: var(--on-main);
  --color-accent: var(--accent);
  /* ... every palette role ... */
}
```

Project-level `@theme` values hold what palette.py does not generate: the font
stack, the one flat base radius (a site shares one flat base radius; only true
circles, square bands and `inner = outer − padding` nested panels differ) and
the 4px spacing base. Keep `@theme` tokens semantic; never write raw hex in a
class or a component.

Stack-aware lint (`design_lint.py`):

- `stack/tailwind-raw-color` fails arbitrary raw colours such as `bg-[#ff0000]`
  or `text-[rgb(...)]`; use a token utility.
- `stack/tailwind-arbitrary-value` warns on non-token arbitrary values such as
  `p-[13px]`, `w-[237px]` or `rounded-[7px]`; use the spacing/radius scale or a
  documented exception. The fixture uses the scale (no arbitrary values).
- `stack/tailwind-default-palette` warns on stock palette classes (`bg-slate-200`,
  `text-zinc-500`, ...) when the project has its own `@theme`; restyle to tokens.
- `slop/tiny-text` also catches `text-[10px]`; keep text at 12px or above.

## Component layer

A component is a named UI unit with:

- anatomy (regions and order), slots/props (what content and labels go in);
- variants (primary/secondary/compact) and states (default, hover, press, focus,
  disabled, loading, empty, error, success, selected);
- one token contract (no raw colours, no stock library theme);
- an owning file or folder in the existing project.

Plain HTML uses a multi-file project: `index.html`, `src/input.css` plus
`styles/tailwind.css`, `src/app.js`, and reusable components as documented
sections/partials or a local build step. Existing framework projects keep their
own idiom (React components, Next.js App Router files with server/client
boundaries, Astro components/scripts, Svelte/Vue components); never flatten them
into one HTML file.

Interactive primitives use a foundations library (Radix UI, Base UI, React Aria,
shadcn/ui, or native `<dialog>`/`<details>` in plain HTML) for behaviour and
accessibility, then restyle radius, colour and type from the project tokens.
Default shadcn/Radix gray/Inter/0.5rem is not a design.

## Edit routing

Inspect before editing. The owning file changes, not a generated duplicate.

| Project type | Find first | Edit | Verify |
|---|---|---|---|
| Plain HTML | `index.html`, linked CSS/JS, local partials | owning HTML/CSS/JS file; shared tokens in one token file | `design_lint.py`, `check.mjs <file>` |
| Tailwind v4 | `src/input.css` / app CSS, `@theme` blocks, component classes | theme bridge/tokens + utility classes in owning markup/components; build output is generated, never hand-edited | project build (`bun run build`) + `design_lint.py` + `check.mjs` |
| React / Vite | `package.json` scripts, `src/App.*`, `src/components/*`, token CSS/theme | owning component + shared token/theme; keep props/slots/states | project typecheck/build/test + `check.mjs --url http://localhost:<port>/...` |
| Next.js App Router | `app/` routes, `components/`, `globals.css` / Tailwind CSS, server/client boundaries | owning server or client component; pass content as props/slots; no client directive on static content | `next build` (or project check) + `check.mjs --url` on the dev server |
| Astro | `src/pages/`, `src/components/`, `src/styles/` | owning `.astro` component, scoped styles and shared token CSS | `astro check` / `astro build` + `check.mjs --url` / built static page |
| Svelte / Vue | `src/routes` or `src/pages`, component files, global token CSS | owning `.svelte`/`.vue` component and shared tokens | project check/build + `check.mjs --url` |
| Existing preview/static site | the page source and its shared CSS | source page first; never edit a generated `_site` / build folder | project build + `design_lint.py` + `check.mjs` |

For URL mode start the project's dev server first:

```bash
bun scripts/check.mjs --url http://127.0.0.1:3000/path --scheme light --wait-for "main" --out /tmp/ui-check
```

It preflights reachability, waits for `readyState`, network settle and fonts,
filters HMR/devtools noise, and verifies overflow, accessible names, touch
targets, radii/lines, halo and art rules. Flow JSON works in URL mode too. Do not
claim framework parity beyond what those commands prove on this project.

## Tailwind v4 fixture

`fixtures/stacks/tailwind4/` is the verified plain multi-file reference:

- `package.json` + `bun.lock`: exact pinned `tailwindcss` and `@tailwindcss/cli`
  versions; `bun install --frozen-lockfile`; `bun run build` regenerates
  `palette-tokens.css`, `palette-theme.css` and the built CSS.
- `src/input.css`: imports Tailwind v4, imports the generated
  `palette-tokens.css` variables and `palette-theme.css` bridge, defines project
  `@theme` values (font, base radius), and component classes/states.
- `index.html` + `src/app.js`: linked built CSS, real copy, accessible controls,
  one `data-component="receipt-row"` block with default/loading/empty/error
  states and keyboard-operable state buttons.
- `styles/tailwind.css`: built by the pinned CLI; never edited by hand.
- `flow.json`: click-through state probe for `check.mjs --flows`.

```bash
cd fixtures/stacks/tailwind4
bun install --frozen-lockfile
bun run build
python3 ../../../scripts/design_lint.py index.html src/input.css
bun ../../../scripts/check.mjs index.html --scheme light --flows flow.json --out /tmp/ui-check-tailwind
```

The fixture is verification material for the skill, not installed or networked by
the repo gate. Skill runtime remains Python stdlib + Bun/Chrome; the theme CLI is
a fixture dependency only.

## Non-goals

- Tailwind v3 configuration support.
- Bundling or running React, Next.js, Astro, Vue, Svelte, or native runtimes.
- A new component assembler or a replacement for a project's own framework.
- Editing generated build output or flattening a framework project into one
  HTML file.
- Claiming framework pixel/a11y verification without running the project's
  commands and `check.mjs --url`.
