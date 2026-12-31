#!/usr/bin/env python3
"""product-ui shot: render a page and look at it, plus a few runtime checks a static linter can't do.

Usage:
  python shot.py page.html [--out shots] [--dark] [--widths 1440 390 320] [--full]
Writes PNGs (light, and dark with --dark) and prints findings:
  horizontal overflow, console errors, failed requests, broken images,
  interactive elements smaller than 44px on touch widths, text smaller than 12px,
  buttons/links with no accessible name, missing visible focus ring on first Tab stop,
  and a first-viewport void ratio (needs Pillow).
Optional dependencies: Playwright + Chromium and Pillow. When Playwright (or Pillow for
the void ratio) is unavailable this tool prints a clear skip line and exits 0 instead
of failing; findings exit 2. Requires: pip install playwright pillow && playwright install chromium.
"""
import argparse, json, os, pathlib, sys


def void_ratio(png, cols, rows):
    """Share of grid cells in the first viewport with almost no visual change (flat background, no ink).
    High values mean empty frames: voids under the content, half-empty heroes, sparse screens."""
    try:
        from PIL import Image, ImageStat
    except Exception:
        return None
    im = Image.open(png).convert('L')
    w, h = im.size
    empty = 0
    for r in range(rows):
        for c in range(cols):
            cell = im.crop((c * w // cols, r * h // rows, (c + 1) * w // cols, (r + 1) * h // rows))
            if ImageStat.Stat(cell).stddev[0] < 2.0:
                empty += 1
    return empty / (cols * rows)

JS = r"""
() => {
  const out = {overflow: document.documentElement.scrollWidth > innerWidth + 1, small: [], tiny: [], noname: [], brokenImgs: []};
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  document.querySelectorAll('a,button,input,select,textarea,[role=button],[tabindex]:not([tabindex="-1"])').forEach(el => {
    if (!vis(el) || el.type === 'hidden') return;
    const r = el.getBoundingClientRect();
    const label = (el.getAttribute('aria-label') || el.innerText || el.value || el.getAttribute('title') || el.getAttribute('placeholder') || '').trim();
    const labelled = label || (el.labels && el.labels.length) || el.getAttribute('aria-labelledby');
    if (!labelled && !el.querySelector('img[alt]:not([alt=""])')) out.noname.push(el.outerHTML.slice(0, 80));
    if ((Math.round(r.width) < 44 || Math.round(r.height) < 44) && !(el.tagName === 'A' && el.closest('p,li') && getComputedStyle(el).display === 'inline')) out.small.push({el: (el.tagName + '.' + (el.className||'')).slice(0, 50), w: Math.round(r.width), h: Math.round(r.height)});
  });
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  while (walker.nextNode()) {
    const n = walker.currentNode; if (!n.textContent.trim()) continue;
    const el = n.parentElement; if (!el || !vis(el) || seen.has(el)) continue; seen.add(el);
    const fs = parseFloat(getComputedStyle(el).fontSize);
    if (fs < 12) out.tiny.push({el: el.tagName, fs, text: n.textContent.trim().slice(0, 30)});
  }
  document.querySelectorAll('img').forEach(i => { if (i.complete && i.naturalWidth === 0) out.brokenImgs.push(i.src.slice(0, 80)); });
  return out;
}
"""


def load_playwright():
    try:
        from playwright.sync_api import sync_playwright
        return sync_playwright
    except Exception as exc:
        first = str(exc).splitlines()[0] if str(exc) else exc.__class__.__name__
        print('shot.py: skipped - Playwright is not installed (%s). Install with: pip install playwright && playwright install chromium' % first)
        return None


def run(url, out, widths, dark, full, wait=1500):
    sync_playwright = load_playwright()
    if sync_playwright is None:
        return None
    pathlib.Path(out).mkdir(parents=True, exist_ok=True)
    try:
        from PIL import Image, ImageStat  # noqa: F401
        has_pillow = True
    except Exception:
        has_pillow = False
        print('shot.py: void ratio skipped - Pillow is not installed (pip install pillow)')
    findings = []
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception as exc:
            first = str(exc).splitlines()[0] if str(exc) else exc.__class__.__name__
            print('shot.py: skipped - Playwright Chromium browser could not launch (%s). Install with: playwright install chromium' % first)
            return None
        schemes = ['light'] + (['dark'] if dark else [])
        for scheme in schemes:
            for w in widths:
                touch = w <= 768
                ctx = b.new_context(viewport={'width': w, 'height': 900 if w > 600 else 844}, color_scheme=scheme,
                                    has_touch=touch, is_mobile=touch, device_scale_factor=2 if touch else 1)
                pg = ctx.new_page()
                errs, failed = [], []
                pg.on('console', lambda m, errs=errs: errs.append(m.text) if m.type == 'error' else None)
                pg.on('pageerror', lambda e, errs=errs: errs.append(str(e)))
                pg.on('requestfailed', lambda r, failed=failed: failed.append(r.url[:80]))
                pg.goto(url, wait_until='load')
                pg.wait_for_timeout(wait)
                name = f'{out}/{scheme}-{w}.png'
                pg.screenshot(path=name, full_page=full)
                vp = name if not full else name
                r = pg.evaluate(JS)
                tag = f'{scheme}@{w}'
                if r['overflow']: findings.append(f'{tag}: horizontal overflow')
                if errs: findings.append(f'{tag}: console errors: {errs[:3]}')
                if failed: findings.append(f'{tag}: failed requests: {failed[:3]}')
                if r['brokenImgs']: findings.append(f'{tag}: broken images: {r["brokenImgs"][:3]}')
                if r['noname']: findings.append(f'{tag}: {len(r["noname"])} controls without accessible name, e.g. {r["noname"][0]}')
                if touch and r['small']: findings.append(f'{tag}: {len(r["small"])} targets under 44px, e.g. {r["small"][:3]}')
                if r['tiny']: findings.append(f'{tag}: {len(r["tiny"])} text nodes under 12px, e.g. {r["tiny"][:2]}')
                # focus ring on first Tab stop
                pg.keyboard.press('Tab')
                ring = pg.evaluate("""() => { const e = document.activeElement; if (!e || e === document.body) return null;
                    const s = getComputedStyle(e); return (s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0) || s.boxShadow !== 'none'; }""")
                if ring is False: findings.append(f'{tag}: first Tab stop has no visible focus ring')
                v = void_ratio(name, 8, 12) if touch else void_ratio(name, 12, 6)
                if v is not None:
                    print(f'void {tag}: {v:.0%} of the first viewport is empty')
                    if v > (0.35 if touch else 0.50):
                        findings.append(f'{tag}: {v:.0%} of the first viewport is empty. Fill it with real secondary content, a product scene, or tighter composition')
                print('saved', name)
                ctx.close()
        b.close()
    return findings


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('page')
    ap.add_argument('--out', default='shots')
    ap.add_argument('--widths', nargs='+', type=int, default=[1440, 390])
    ap.add_argument('--dark', action='store_true')
    ap.add_argument('--full', action='store_true')
    ap.add_argument('--wait', type=int, default=1500, help='ms to wait after load so skeletons, timers and entrances settle')
    a = ap.parse_args()
    url = a.page if a.page.startswith('http') else 'file://' + os.path.abspath(a.page)
    f = run(url, a.out, a.widths, a.dark, a.full, a.wait)
    if f is None:
        sys.exit(0)
    print('\n' + ('\n'.join('- ' + x for x in f) if f else 'No runtime findings.'))
    sys.exit(2 if f else 0)
