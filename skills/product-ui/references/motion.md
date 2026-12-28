# Motion and sticky behaviour

Motion is a designed layer, not a transition added at the end. A marketing or
landing page needs one memorable motion moment plus responsive feedback; an
app uses motion only where it explains cause, context or state. Every animated
page still makes sense with `prefers-reduced-motion: reduce`.

## Motion budget

| Moment | Duration | Easing | Rule |
|---|---|---|---|
| Hero entrance | 420-650ms, 60-90ms stagger | out `cubic-bezier(.2,.7,.2,1)` | opacity + 12-22px translate; reveal once |
| Ambient field / orbit | 24-48s linear loop | linear | slow, low-contrast, behind content; nothing else loops |
| Scroll reveal | 500-700ms | out | opacity + translate; IntersectionObserver; never on every render |
| Hover / press | 80-160ms | out | tone step plus press scale/translate; no hover scale |
| Disclosure / panel | 180-260ms in, 120-180ms out | out / in | opacity + grid-rows or transform; interruptible |
| Sticky header state | 140-200ms | out | border/shadow fades in after 4-12px scroll |
| Confirmation (copy, save) | 120-200ms | out | icon/text swap in place; announced via live status |

Rules: animate only `transform`, `opacity`, or a purposeful `clip-path`/filter;
never `transition: all`, `height: auto` or layout width; keep one signature
motion per page; never animate keyboard-initiated actions or make a user wait
for an entrance; do not use pulsing, blinking or bouncing loops.

## CSS recipes

```css
@keyframes rise-in { from { opacity: 0; transform: translateY(18px); } to { opacity: 1; transform: none; } }
.hero-rise { animation: rise-in 560ms cubic-bezier(.2,.7,.2,1) both; }
.hero-rise-2 { animation-delay: 90ms; }
.hero-rise-3 { animation-delay: 180ms; }

@keyframes orbit { to { transform: rotate(360deg); } }
.hero-ring { animation: orbit 42s linear infinite; }

/* Scroll reveal: JS adds .reveal-pending only when motion is allowed, then .in on intersect */
.reveal { transition: opacity 600ms cubic-bezier(.2,.7,.2,1), transform 600ms cubic-bezier(.2,.7,.2,1); }
.reveal-pending { opacity: 0; transform: translateY(20px); }
.reveal.in { opacity: 1; transform: none; }

/* Sticky header: translucent surface, depth/shadow only when stuck (a hairline is optional) */
.site-header { position: sticky; top: 0; z-index: 30; transition: box-shadow 160ms ease-out, background-color 160ms ease-out; }
.site-header[data-stuck="true"] { background: color-mix(in srgb, var(--bg) 98%, transparent); box-shadow: 0 12px 32px color-mix(in srgb, var(--shadow) 30%, transparent); }
```

Sticky contract: `<header>` is `position: sticky` (or fixed), top 0, with a
semi-opaque ground plus optional blur only on the header; a small scroll
threshold toggles `data-stuck`; `html` uses `scroll-padding-top` and each
`section[id]` uses `scroll-margin-top` equal to the header height plus a gap;
mobile keeps a single-row header (hide secondary links if needed) so it does
not eat the viewport.

Reduced motion:

```css
@media (prefers-reduced-motion: reduce) {
  :root *, :root *::before, :root *::after { animation: none; transition: none; scroll-behavior: auto; }
}
```

In JavaScript, gate observers and animated counters with
`matchMedia('(prefers-reduced-motion: reduce)').matches`; the static composition
must show all content and the final state immediately.

## Verify

- `design_lint.py` requires a landing page (`body[data-surface="landing"]`) to
  contain real keyframe/entrance motion and a reduced-motion path, and checks
  sticky-header CSS when a `<header>` exists.
- `check.mjs` renders 1440x900 and 390x844; add a flow or browser probe that
  scrolls, confirms `position: sticky` with `data-stuck="true"`, checks copy
  confirmation and theme toggle, and repeats under `reducedMotion: reduce`.
- Watch for blank first paint, hidden content without JS, layout shift, hover
  scale, `transition: all`, multiple looping elements and motion that competes
  with reading. One signature moment beats five small ones.
