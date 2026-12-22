# product-ui runtime proof

The design skill owns the style system, static lint and rendered screenshot check. Browser-driven flow proof stays composable with the repo's browser verification skill: `check.mjs` is the fast page proof; browser verification adds interaction video, console/network logs, accessibility tree, trace and Core Web Vitals when the change needs them.

## Required proof for a page change

1. **Static floor:** `python3 scripts/design_lint.py <changed files>` exits 0 or each warning is waived in `STYLE.md` with a reason.
2. **Contrast:** `python3 scripts/palette.py --main "#hex"` reports `0 low` for the tokens actually used in light and dark.
3. **Render check:** `bun scripts/check.mjs <file.html> --scheme dark --out docs/evidence/<slug>/ui-check` (or `--url <dev-server>`) exits 0 and writes `desktop-dark.png` at 1440×900 and `mobile-dark.png` at 390×844. Repeat with `--scheme light` when light mode is in scope. Open both PNGs and inspect hierarchy, fold, composition, overflow and touch targets.
4. **Accessibility:** `check.mjs` fails on unnamed controls and undersized text/targets; read its output. For semantic/keyboard/focus evidence beyond the automated check, run the browser verification procedure and record the accessibility tree plus keyboard result.
5. **States and flows:** `--states` for hidden `[data-state-panel]` states; `--flows <flow.json>` for click-through proof. A skipped state or flow is a failure.
6. **Evidence:** keep the command, exit code, output lines and PNG paths in the final proof report. A mental render is a stated gap, not a pass.

## Composition with browser verification

Use `product-ui` for the style gate, tokens, lint and rendered 1440/390 pages. If the change includes interaction, multi-step flow, network behavior or a real browser session, compose with `browser-verify` (fallback: drive the available browser tool yourself) and keep its named artifacts alongside the two screenshots. Do not duplicate browser work: run the page render check first, then add only the missing flow/video/trace evidence.

For apps and multi-screen flows, the clickable prototype runs before the real build and is never shipped; the final build still passes the same lint, contrast, render and state checks.
