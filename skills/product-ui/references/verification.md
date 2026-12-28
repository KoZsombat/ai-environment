# product-ui runtime proof

The design skill owns the style system, design board, static lint and rendered screenshot check. Browser-driven flow proof stays composable with the repo's browser verification skill: `check.mjs` is the fast page proof; browser verification adds interaction video, console/network logs, accessibility tree, trace and Core Web Vitals when the change needs them.

## Required proof for a page change

1. **Static floor:** `python3 scripts/design_lint.py <changed files>` exits 0 or each warning is waived in `STYLE.md` with a reason.
2. **Contrast and tokens:** `python3 scripts/palette.py --main "#hex"` reports `0 low` for the tokens actually used in light and dark; use `--tonal` when keeping a brand hue and the `--tailwind` theme bridge for the verified multi-file fixture.
3. **Design board (open direction):** after the question gate, `python3 scripts/design_board.py init brief.json --out design/` writes five frames, `design.json`, `review.html`; `apply` must exit 0 with conflicts resolved. Use `serve ... --site <local-site>` to edit a real local site and export `site-edited.html` without touching source files.
4. **Render check:** `bun scripts/check.mjs <file.html> --scheme dark --out docs/evidence/<slug>/ui-check` (or `--url <dev-server>`) exits 0 and writes `desktop-dark.png` at 1440×900 and `mobile-dark.png` at 390×844. Repeat with `--scheme light` only when the brief explicitly asks for both modes; a dark-only brief has no light CSS, toggle or light render. Open both PNGs and inspect hierarchy, fold, composition, overflow, touch targets, halo, radii, dividers, art contract and hidden states.
5. **Accessibility:** `check.mjs` fails on unnamed controls and undersized text/targets; read its output. For semantic/keyboard/focus evidence beyond the automated check, run the browser verification procedure and record the accessibility tree plus keyboard result.
5a. **Figma, brand, motion and shell:** run `figma_handoff.py` on the Figma manifest when one exists (or record the unavailable fallback in `STYLE.md`); run `brand_check.py` on any new or changed logo; prove sticky header (`position: sticky`, `data-stuck` after scroll, matching scroll offsets), purposeful landing animation and reduced-motion still; confirm equal section top/bottom padding and aligned labels/captions on the rendered PNGs.
6. **States, flows and art:** `--states` for hidden `[data-state-panel]` states; `--flows <flow.json>` for click-through proof; check art backdrops use local/deterministic assets with `data-art`/`data-focal`/`data-contrast` and no remote image. A skipped state or flow is a failure.
7. **Evidence:** keep the command, exit code, output lines and PNG paths in the final proof report. A mental render is a stated gap, not a pass.

## Composition with browser verification

Use `product-ui` for the style gate, design board, tokens, lint and rendered 1440/390 pages. If the change includes interaction, multi-step flow, network behavior or a real browser session, compose with `browser-verify` (fallback: drive the available browser tool yourself) and keep its named artifacts alongside the two screenshots. Do not duplicate browser work: run the page render check first, then add only the missing flow/video/trace evidence.

For apps and multi-screen flows, the clickable prototype runs before the real build and is never shipped; the final build still passes the same lint, contrast, render, art and state checks.
