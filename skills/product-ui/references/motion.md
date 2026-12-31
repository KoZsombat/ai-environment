# Motion

Motion follows the brief, not a menu. Start by asking what the motion is for and what it should make the user understand, feel or notice: state change, spatial relationship, process progress, attention or a deliberate brand moment. The user guides the outcome — ask what should move, why, how much and what it should communicate about their subject. There are no preset templates and no canned animation menus here; choose or write the motion that fits this brief.

## Choose the technique from constraints

Decide in this order, moving down only when the simpler option cannot achieve the brief:

1. **CSS, WAAPI or the existing style system** — transitions, `@keyframes`, `transition`, `animation`, Web Animations API. Default for state feedback, enters/leaves, small reveals and anything that stays on the compositor.
2. **IntersectionObserver, scroll-driven animation or scroll-linked CSS** — for reveals or progress tied to scroll/position. Keep content readable without motion and never trap or hijack scrolling.
3. **Canvas or SVG** — only when the brief needs drawing, many moving objects, generated frames or vector morphing that CSS cannot express cleanly. Keep it bounded, handle resizing and pause when offscreen or hidden.
4. **Optional libraries** (animation or rendering) — only with explicit approval, when nothing above fits the brief and the added weight is justified. Record the approval and why in `DESIGN.md`.

Accessibility and performance constraints are part of the choice, not an afterthought: keyboard, focus order, reading order, contrast and reduced-motion behaviour must work when motion is removed.

## Performance budget

- Animate transform and opacity; avoid width, height, top, left, margin and padding. Colour changes are fine when small.
- Product feedback stays quick: press ~100–160ms, enter/leave ~160–300ms, modals ≤500ms. Motion over 500ms needs a brief-earned reason.
- Keep work off the main thread where possible; avoid large repaints, layout thrash, per-frame allocations and layout reads in animation loops.
- Pause or stop work when the element is offscreen, the tab is hidden or the user has not asked for it. No scroll-jacking, no decorative autoplaying loops and no continuous motion that competes with reading.
- Prefer the simplest mechanism that meets the budget. Fewer moving elements usually reads as more intentional.

## Reduced-motion path

Every animation has a reduced-motion path in this page/code, not only in a doc:

- CSS: a `@media (prefers-reduced-motion: reduce)` block that removes or replaces non-essential transitions and animations with an instant or opacity-only change that keeps the same meaning.
- JavaScript: any `requestAnimationFrame`/`setInterval` loop checks `prefers-reduced-motion` (CSS media query or `matchMedia('(prefers-reduced-motion: reduce)')`) in the same file and either skips the loop or runs a single static frame. The lint rule `quality/reduced-motion-js` fails unguarded loops, and `quality/reduced-motion` fails pages with motion and no reduced-motion path.
- Reduced motion must not remove state, feedback, progress or content; it only removes or simplifies the movement.

## Proof: multi-frame and interactive checks

Single screenshots cannot prove motion. Run the browser check and capture multiple frames over time, then inspect the frames and the states around them:

```
bun scripts/check.mjs path/to/index.html --frames 0,120,240,360
```

`--frames` writes sequential desktop frames named `desktop-<scheme>-frame-<ms>.png` (for the chosen `--scheme`) to the output folder so timing, easing, layout stability and final rest state can be compared. Verify the start, mid-transition and rest frames, check reduced-motion behaviour with the flow action `reducedMotion` or a reduced-motion browser run, and confirm no horizontal overflow, console errors or stuck states. Use `--json` and the `check.mjs` flows to prove the interaction that triggers the motion, not just its idle page.

Record what the motion is for, which technique was chosen and why, the reduced-motion behaviour and where the frames live in `DESIGN.md`/evidence.
