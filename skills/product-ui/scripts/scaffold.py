#!/usr/bin/env python3
"""Generate a complete static UI prototype from a user brief.

Usage:
  python3 scaffold.py --brief site.json --out prototype/ [--kind landing|app|story]
  python3 scaffold.py --brief site.json --out directions/ --kind landing --layout centred --pwa

Brief keys (all optional except main/name/headline for useful output):
  name, description, headline, subline, look, main, mode, surface, density, radius,
  layout (split|centred|editorial), cta:{label,href}, secondary:{label,href},
  kind (landing|app|story), pwa (bool), features:[{title,body}], stats:[{value,label}],
  calculator:{title,subtitle,total,currency,items:[{label,amount,checked}]},
  faq:[{q,a}], tabs:[{name,title,body}], art:{prompt,palette,motifs,mood,composition,density,
  style,seed,size,alt}, seed, nav:[{label,href}], rows:[{name,status,value}], url.
Writes index.html, tokens.css, components.css, interactions.js, icon.svg, optional
art-*.svg, manifest.webmanifest/sw.js (pwa), flows.json (demo flow for check.mjs),
DESIGN.md. No network, stdlib only; uses tokens.py and art.py alongside.
"""
import argparse, json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
import tokens as tok  # noqa: E402
import art as artmod  # noqa: E402


def esc(v):
    import html
    return html.escape(str(v if v is not None else ""), quote=True)


def load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"scaffold: cannot read brief: {e}", file=sys.stderr)
        sys.exit(2)


def art_palette(colors):
    cols = [colors["bg"], colors["text"], colors["action"], colors["accent"]]
    chrom = sum(1 for c in cols if artmod.is_chromatic(c))
    if chrom < 2:
        cols += ["#0B5D4F", "#D6B992"]
    return cols[:6]


def ensure_art(data, seed, path, kind="backdrop"):
    if kind == "mark":
        svg, meta = artmod.mark_svg(data, seed)
    else:
        svg, meta = artmod.backdrop_svg(data, seed)
    Path(path).write_text(svg, encoding="utf-8")
    return meta


def header_html(b, brand_name, nav_items):
    links = "".join(
        f'<a href="{esc(item.get("href", "#"))}">{esc(item.get("label", "Link"))}</a>'
        for item in nav_items
    )
    return f'''<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header" data-auto-hide>
  <div class="container site-header__inner">
    <a class="brand" href="#top"><img src="icon.svg" alt="" width="40" height="40"><span>{esc(brand_name)}</span></a>
    <nav class="nav" aria-label="Primary">{links}</nav>
    <div class="actions"><button type="button" class="btn btn-secondary" data-dialog-open="info-dialog" aria-expanded="false">How it works</button></div>
  </div>
</header>'''


def dialog_html(name, headline):
    return f'''<dialog id="info-dialog" class="dialog" aria-labelledby="info-dialog-title">
  <div class="dialog__head">
    <h2 id="info-dialog-title">{esc(name)} at a glance</h2>
    <button type="button" class="icon-btn" data-dialog-close aria-label="Close dialog">×</button>
  </div>
  <p>{esc(headline)}</p>
  <div class="actions" style="margin-top:var(--space-6)">
    <button type="button" class="btn btn-secondary" data-dialog-close>Close</button>
  </div>
</dialog>'''


def calculator_html(calc):
    title = esc(calc.get("title", "Calculate your number"))
    subtitle = esc(calc.get("subtitle", "Toggle items to see the result."))
    total = float(calc.get("total", 0))
    currency = calc.get("currency", "USD")
    items = calc.get("items", [])
    rows = []
    for it in items:
        label = esc(it.get("label", "Item"))
        amount = float(it.get("amount", 0))
        checked = " checked" if it.get("checked") else ""
        rows.append(
            f'<label class="check"><input type="checkbox" data-calculator-item data-amount="{amount:g}"{checked}>'
            f'<span>{label}</span><span class="check__amount">{esc(currency)} {amount:,.0f}</span></label>'
        )
    return f'''<section class="section section--subtle" id="calculator" aria-labelledby="calc-title">
  <div class="container">
    <div class="section__head"><h2 id="calc-title">{title}</h2><p class="lead">{subtitle}</p></div>
    <div class="calculator" data-calculator data-total="{total:g}" data-currency="{esc(currency)}">
      <div class="calculator__list">{''.join(rows)}</div>
      <div class="calculator__result">
        <p class="card__meta">Result</p>
        <output class="calculator__output" data-calculator-output aria-live="polite"></output>
        <p class="help" data-calculator-breakdown></p>
      </div>
    </div>
  </div>
</section>'''


def tabs_html(tabs):
    tabs = tabs or [
        {"name": "default", "title": "Default", "body": "The populated state shows the real content and next action."},
        {"name": "empty", "title": "Empty", "body": "Nothing here yet. Add the first item to see it in this list."},
        {"name": "loading", "title": "Loading", "body": "Loading your latest changes."},
        {"name": "error", "title": "Error", "body": "We couldn't save. Your draft is still here. Try again."},
    ]
    buttons = []
    panels = []
    for i, t in enumerate(tabs):
        name = t.get("name") or f"panel-{i + 1}"
        title = t.get("title") or name.title()
        sel = "true" if i == 0 else "false"
        buttons.append(f'<button type="button" class="tab" role="tab" id="tab-{esc(name)}" aria-controls="panel-{esc(name)}" aria-selected="{sel}" tabindex="{"0" if i == 0 else "-1"}">{esc(title)}</button>')
        body = esc(t.get("body", ""))
        hidden = "" if i == 0 else " hidden"
        special = ""
        if name == "loading":
            special = '<span class="skeleton" aria-hidden="true"></span><p class="small muted">Loading your latest changes.</p>'
        elif name == "empty":
            special = f'<p>{body}</p>'
        else:
            special = f'<p>{body}</p>'
        panels.append(f'<div class="state-panel{" state-panel--empty" if name == "empty" else ""}{" state-panel--error" if name == "error" else ""}" id="panel-{esc(name)}" role="tabpanel" aria-labelledby="tab-{esc(name)}" data-state-panel="{esc(name)}"{hidden}>{special}</div>')
    return f'''<section class="section" id="states" aria-labelledby="states-title">
  <div class="container">
    <div class="section__head"><h2 id="states-title">Every state, not just the happy path</h2><p class="lead">Tabs probe the default, empty, loading and error states.</p></div>
    <div data-tabs>
      <div class="tabs" role="tablist" aria-label="State preview">{''.join(buttons)}</div>
      {''.join(panels)}
    </div>
  </div>
</section>'''


def app_html(b, art_info):
    name = esc(b.get("name", "Studio"))
    headline = esc(b.get("headline", "A calmer workspace"))
    subline = esc(b.get("subline", "See what matters now and act in one place."))
    nav = b.get("nav") or [{"label": "Overview", "href": "#overview"}, {"label": "Items", "href": "#items"}, {"label": "Settings", "href": "#settings"}]
    side_parts = []
    for i, n in enumerate(nav):
        current = ' aria-current="page"' if i == 0 else ''
        side_parts.append(f'<a href="{esc(n.get("href", "#"))}"{current}>{esc(n.get("label", "Link"))}</a>')
    side = "".join(side_parts)
    rows = b.get("rows") or [
        {"name": "Sample brief", "status": "Draft", "value": "Today"},
        {"name": "Polish pass", "status": "Ready", "value": "Tomorrow"},
        {"name": "Review", "status": "Done", "value": "Earlier"},
    ]
    trs = "".join(f'<tr><td>{esc(r.get("name", "Sample"))}</td><td>{esc(r.get("status", "Draft"))}</td><td class="num">{esc(r.get("value", "—"))}</td></tr>' for r in rows)
    stats = b.get("stats") or []
    stat_html = ""
    if stats:
        cells = "".join(f'<div class="stat"><span class="stat__value">{esc(s.get("value", ""))}</span><span class="stat__label">{esc(s.get("label", ""))}</span></div>' for s in stats)
        stat_html = f'<div class="stat-grid">{cells}</div>'
    calc = calculator_html(b["calculator"]) if b.get("calculator") else ""
    return f'''<div class="app-shell">
  <aside class="sidebar" aria-label="Application">
    <a class="brand" href="#top"><img src="icon.svg" alt="" width="40" height="40"><span>{name}</span></a>
    <nav aria-label="App">{side}</nav>
    <p class="small muted">Static UI prototype</p>
  </aside>
  <main id="main" class="app-main">
    <div class="app-bar">
      <div><h1>{headline}</h1><p class="lead">{subline}</p></div>
      <div class="actions"><button type="button" class="btn btn-primary">Create item</button><button type="button" class="btn btn-secondary" data-dialog-open="info-dialog" aria-expanded="false">How it works</button></div>
    </div>
    {stat_html}
    <section class="panel" id="items" aria-labelledby="items-title">
      <div class="panel__head"><h2 id="items-title">Recent items</h2><span class="badge">Sample data</span></div>
      <div class="table-wrap"><table class="data-table"><thead><tr><th>Name</th><th>Status</th><th>Updated</th></tr></thead><tbody>{trs}</tbody></table></div>
    </section>
    {tabs_html(b.get("tabs"))}
    {calc}
  </main>
</div>'''


def story_html(b, art_files):
    name = esc(b.get("name", "Story"))
    headline = esc(b.get("headline", "A story in three scenes"))
    subline = esc(b.get("subline", "One continuous scroll-driven visual narrative."))
    sections = b.get("story") or [
        {"title": "The opening", "body": "One scene, one idea, a clear visual world for the product."},
        {"title": "The turn", "body": "Scroll progress drives depth, focus and the next visual layer."},
        {"title": "The landing", "body": "The story ends on the action and the next step."},
    ]
    parts = []
    for i, s in enumerate(sections):
        img = f'art-{min(i + 1, len(art_files))}.svg' if art_files else "icon.svg"
        tag = "h1" if i == 0 else "h2"
        parts.append(f'''<section class="film-section" aria-labelledby="story-{i + 1}">
  <div class="film-stage" data-scroll-layer data-scroll-speed="{28 + i * 12}">
    <img class="film-art" src="{img}" alt="" width="1440" height="640">
  </div>
  <div class="container film-copy" data-scroll-layer data-scroll-speed="{-(18 + i * 6)}">
    <p class="kicker">Scene {i + 1}</p>
    <{tag} id="story-{i + 1}">{esc(s.get("title", headline if i == 0 else name))}</{tag}>
    <p class="lead">{esc(s.get("body", subline))}</p>
    {f'<div class="actions"><a class="btn btn-primary" href="{esc((b.get("cta") or {}).get("href", "#calculator"))}">{esc((b.get("cta") or {}).get("label", "Take the next step"))}</a></div>' if i == 0 else ''}
  </div>
</section>''')
    return f'<div class="film" data-scroll-film>{"".join(parts)}</div>'


def landing_html(b, art_info, art_file):
    name = esc(b.get("name", "Studio"))
    headline = esc(b.get("headline", "A clearer way to ship your next idea"))
    subline = esc(b.get("subline", "Make the product easy to understand, try and trust."))
    cta = b.get("cta") or {"label": "Start with a sample", "href": "#calculator" if b.get("calculator") else "#features"}
    secondary = b.get("secondary") or {"label": "See how it works", "href": "#faq"}
    look = esc(b.get("look", "Clear, calm, specific"))
    layout = b.get("layout") or "split"
    hero_cls = {"centred": "hero hero--centred", "editorial": "hero hero--editorial"}.get(layout, "hero")
    art = ""
    hero_bg = ""
    if art_file:
        art = f'<figure class="art-contained"><img src="{esc(art_file)}" alt="{esc(art_info.get("alt") or "")}" width="720" height="320"></figure>'
        hero_bg = f'<figure class="art-bg__media" data-art data-layout="cover" data-bleed="full" data-contrast="scrim" aria-hidden="true"><img src="{esc(art_file)}" alt="" width="1440" height="640"></figure><div class="art-bg__scrim" aria-hidden="true"></div>'
    features = b.get("features") or [
        {"title": "One clear action", "body": "Every screen has a primary path and a quiet escape hatch."},
        {"title": "Real states", "body": "Loading, empty, error, offline and long-text states are designed up front."},
        {"title": "Accessible by default", "body": "Keyboard, focus, contrast, targets and reduced motion are part of the build."},
    ]
    feat_cards = []
    for i, f in enumerate(features[:5]):
        feat_cards.append(f'<article class="card{" card--raised" if i == 0 else ""}"><h3 class="card__title">{esc(f.get("title", "Feature"))}</h3><p class="card__meta">{esc(f.get("body", ""))}</p></article>')
    stats = b.get("stats") or []
    stats_html = ""
    if stats:
        stats_html = '<section class="section" id="proof" aria-labelledby="proof-title"><div class="container"><div class="section__head"><h2 id="proof-title">Proof you can check</h2></div><div class="stat-grid">' + "".join(f'<div class="stat"><span class="stat__value">{esc(s.get("value", ""))}</span><span class="stat__label">{esc(s.get("label", ""))}</span></div>' for s in stats) + '</div></div></section>'
    calc = calculator_html(b["calculator"]) if b.get("calculator") else ""
    faq = b.get("faq") or [
        {"q": "What do I need to bring?", "a": "Your content, brand assets and any references you like. The prototype uses them directly."},
        {"q": "Can I change the direction?", "a": "Yes. Iterate on the prototype until the structure and look feel right."},
    ]
    faq_html = '<section class="section" id="faq" aria-labelledby="faq-title"><div class="container"><div class="section__head"><h2 id="faq-title">Questions</h2></div><div class="accordion">' + "".join(f'<details class="accordion-item" data-animated><summary>{esc(item.get("q", "Question"))}</summary><div class="accordion-body"><p>{esc(item.get("a", ""))}</p></div></details>' for item in faq) + '</div></div></section>'
    return f'''<section class="{hero_cls}{' art-bg' if art_file else ''}" id="top" aria-labelledby="hero-title">
  {hero_bg}
  <div class="container">
    <div class="hero__copy">
      <span class="kicker">{esc(look)}</span>
      <h1 id="hero-title" class="display">{headline}</h1>
      <p class="lead">{subline}</p>
      <div class="actions">
        <a class="btn btn-primary" href="{esc(cta.get("href", "#features"))}">{esc(cta.get("label", "Get started"))}</a>
        <a class="btn btn-secondary" href="{esc(secondary.get("href", "#faq"))}">{esc(secondary.get("label", "Learn more"))}</a>
      </div>
    </div>
    {art}
  </div>
</section>
<section class="section" id="features" aria-labelledby="features-title">
  <div class="container">
    <div class="section__head"><h2 id="features-title">Built around what people need</h2><p class="lead">Content, states and hierarchy are designed before decoration.</p></div>
    <div class="bento">{''.join(feat_cards)}</div>
  </div>
</section>
{f'<figure class="art-drop" data-art data-layout="cover" data-bleed="full" data-contrast="contained" aria-hidden="true"><img src="{esc(art_file)}" alt="" width="1440" height="640" loading="lazy"></figure>' if art_file else ''}
{stats_html}
{tabs_html(b.get("tabs"))}
{calc}
{faq_html}
<section class="section" aria-labelledby="cta-title">
  <div class="container">
    <div class="cta-band">
      <div><h2 id="cta-title">Ready to make the first version?</h2><p class="muted">Review the prototype, choose what to change and say final when it is right.</p></div>
      <a class="btn" href="{esc(cta.get("href", "#top"))}">{esc(cta.get("label", "Get started"))}</a>
    </div>
  </div>
</section>'''


def footer_html(b, nav_items):
    links = "".join(f'<a class="link-action" href="{esc(item.get("href", "#"))}">{esc(item.get("label", "Link"))}</a>' for item in nav_items[:4])
    return f'''<footer class="site-footer"><div class="container footer-grid"><span>{esc(b.get("name", "Studio"))} — static prototype</span><nav class="cluster" aria-label="Footer">{links}</nav></div></footer>'''


def main():
    ap = argparse.ArgumentParser(description="Generate a static UI prototype from a brief.")
    ap.add_argument("--brief", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--kind", choices=["landing", "app", "story"])
    ap.add_argument("--layout", choices=["split", "centred", "editorial"])
    ap.add_argument("--pwa", action="store_true")
    ap.add_argument("--seed", default=None)
    a = ap.parse_args()
    b = load(a.brief)
    if not isinstance(b, dict):
        print("scaffold: brief must be a JSON object", file=sys.stderr)
        return 2
    if a.kind:
        b["kind"] = a.kind
    if a.layout:
        b["layout"] = a.layout
    if a.pwa:
        b["pwa"] = True
    kind = b.get("kind", "landing")
    main_hex = b.get("main", "#0B5D4F")
    mode = b.get("mode", "both")
    surface = b.get("surface", "marketing" if kind == "landing" else "app")
    density = b.get("density", "comfortable")
    radius = b.get("radius", "friendly")
    if not tok.HEX_RE.match(str(main_hex)):
        print("scaffold: main must be a hex colour", file=sys.stderr)
        return 2
    pal = tok.build_colors(str(main_hex))
    themes = ["light", "dark"] if mode == "both" else [mode]
    checks = tok.report(pal, themes)
    low = [c for c in checks if not c["ok"]]
    if low:
        for c in low:
            print(f"scaffold: token contrast low: {c}", file=sys.stderr)
        return 2
    fonts = {
        "sans": b.get("font_sans") or "system-ui, sans-serif",
        "display": b.get("font_display") or b.get("font_sans") or "system-ui, sans-serif",
        "mono": b.get("font_mono") or "ui-monospace, monospace",
        "reason": b.get("font_reason") or "User brief",
    }
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    css = tok.tokens_css(pal, mode, surface, density, radius, fonts)
    (out / "tokens.css").write_text(css, encoding="utf-8")
    (out / "components.css").write_text((SKILL / "assets" / "components.css").read_text(encoding="utf-8"), encoding="utf-8")
    (out / "interactions.js").write_text((SKILL / "assets" / "interactions.js").read_text(encoding="utf-8"), encoding="utf-8")

    colors = pal["dark"] if mode == "dark" else pal["light"]
    art_pal = art_palette(colors)
    seed = a.seed or b.get("seed", 1)
    name = b.get("name", "Studio")
    icon_data = {"name": name, "idea": b.get("look") or b.get("description") or b.get("headline") or "product idea", "prompt": b.get("look", ""), "palette": art_pal, "style": b.get("type_style", ""), "font": b.get("font_display") or b.get("font") or fonts["display"], "tagline": b.get("tagline", "")}
    try:
        logo_files, logo_meta = artmod.logo_bundle(icon_data, seed)
        logo_kinds = {"icon.svg": "mark", "favicon.svg": "favicon", "wordmark.svg": "wordmark", "logo.svg": "logo"}
        for fn, logo_kind in logo_kinds.items():
            src = "mark.svg" if fn == "icon.svg" else fn
            (out / fn).write_text(logo_files[src], encoding="utf-8")
            errs, _ = artmod.check_svg(str(out / fn), logo_kind)
            if errs:
                print(f"scaffold: logo check failed for {fn}: {errs}", file=sys.stderr)
                return 2
    except Exception as e:
        print(f"scaffold: logo package failed: {e}", file=sys.stderr)
        return 2
    art_files = []
    art_info = {}
    if kind == "story" or b.get("art"):
        ab = b.get("art") if isinstance(b.get("art"), dict) else {}
        ab = dict(ab)
        ab.setdefault("prompt", b.get("look") or b.get("headline") or name)
        ab.setdefault("palette", art_pal)
        ab.setdefault("seed", seed)
        seeds = ["1", "2", "3"] if kind == "story" else [str(seed)]
        for i, s in enumerate(seeds):
            fn = f"art-{i + 1}.svg"
            meta = ensure_art(ab, s, out / fn, kind="backdrop")
            art_files.append(fn)
            if not art_info:
                art_info = {"alt": ab.get("alt", ""), "meta": meta}
    nav = b.get("nav") or [{"label": "Product", "href": "#features"}, {"label": "How it works", "href": "#states"}, {"label": "FAQ", "href": "#faq"}]
    if kind == "app":
        main_inner = app_html(b, art_info)
    else:
        main_inner = story_html(b, art_files) if kind == "story" else landing_html(b, art_info, art_files[0] if art_files else None)
    header = header_html(b, name, nav) if kind != "app" else ""
    desc = b.get("description") or b.get("subline") or b.get("headline") or name
    title = f"{name} — {b.get('headline', 'UI prototype')}"
    canonical = f'<link rel="canonical" href="{esc(b["url"])}">\n' if b.get("url") else ""
    pwa = bool(b.get("pwa"))
    pwa_link = ""
    html = f'''<!doctype html>
<html lang="en" data-sw="{'true' if pwa else 'false'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="icon.svg">
<meta name="twitter:card" content="summary">
{canonical}{pwa_link}<link rel="icon" href="favicon.svg" type="image/svg+xml">
 <link rel="stylesheet" href="tokens.css">
 <link rel="stylesheet" href="components.css">
 <script src="interactions.js" defer></script>
 <style>
 :focus-visible{{outline:2px solid var(--color-focus);outline-offset:2px}}
 @media (prefers-reduced-motion: reduce){{
   *{{transition-duration:1ms !important;animation-duration:1ms !important}}
 }}
 </style>
 </head>
<body>
{header}
<main id="main">
{main_inner}
{dialog_html(name, desc) if kind != 'app' or True else ''}
</main>
{footer_html(b, nav) if kind != 'app' else '<nav class="bottom-nav" aria-label="Mobile"><a href="#main" aria-current="page">Home</a><a href="#items">Items</a><a href="#states">States</a></nav>'}
</body>
</html>
'''
    (out / "index.html").write_text(html, encoding="utf-8")
    if pwa:
        manifest = {
            "name": name, "short_name": name[:12], "start_url": "./index.html", "display": "standalone",
            "background_color": colors["bg"], "theme_color": colors["action"],
            "icons": [{"src": "icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"}],
        }
        (out / "manifest.webmanifest").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        shell = ["index.html", "tokens.css", "components.css", "interactions.js", "icon.svg", "favicon.svg", "logo.svg", "wordmark.svg", "manifest.webmanifest"] + art_files
        sw_js = """const CACHE = 'product-ui-shell-v1';
const SHELL = %s;
self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  e.respondWith(
    caches.match(e.request).then(hit => hit || fetch(e.request).then(res => {
      const copy = res.clone();
      caches.open(CACHE).then(c => c.put(e.request, copy));
      return res;
    }).catch(() => caches.match('./index.html')))
  );
});
""" % json.dumps(shell, indent=2)
        (out / "sw.js").write_text(sw_js, encoding="utf-8")
    flow_steps = [
        {"action": "click", "selector": '[data-dialog-open="info-dialog"]'},
        {"action": "expect", "selector": "#info-dialog", "visible": True},
        {"action": "click", "selector": "#info-dialog [data-dialog-close]"},
        {"action": "expect", "selector": "#info-dialog", "visible": False},
    ]
    if kind == "landing":
        flow_steps += [
            {"action": "click", "selector": "details.accordion-item summary"},
            {"action": "wait", "ms": 320},
            {"action": "expect", "selector": "details.accordion-item .accordion-body", "visible": True},
            {"action": "click", "selector": "details.accordion-item summary"},
            {"action": "wait", "ms": 150},
            {"action": "expect", "selector": "details.accordion-item .accordion-body", "visible": False},
        ]
    if kind != "story":
        flow_steps += [
            {"action": "click", "selector": "#tab-empty"},
            {"action": "expect", "selector": "#panel-empty", "visible": True},
            {"action": "expect", "selector": "#panel-default", "visible": False},
            {"action": "click", "selector": "#tab-default"},
        ]
    if b.get("calculator") and kind != "story":
        calc = b["calculator"]
        items = calc.get("items", [])
        if items:
            first = str(items[0].get("label", "item")).strip().lower().replace(" ", "-")
            total = float(calc.get("total", 0))
            amount = float(items[0].get("amount", 0))
            fmt = lambda n: f"{n:,.0f}"
            checked = bool(items[0].get("checked"))
            flow_steps += [
                {"action": "expect", "selector": "[data-calculator-output]", "text": fmt(total - amount if checked else total)},
                {"action": "check", "selector": f"#calc-{first}", "checked": not checked},
                {"action": "expect", "selector": "[data-calculator-output]", "text": fmt(total if checked else total - amount)},
                {"action": "check", "selector": f"#calc-{first}", "checked": checked},
                {"action": "expect", "selector": "[data-calculator-output]", "text": fmt(total - amount if checked else total)},
            ]
    flow = {"flows": [{"name": "interactive", "steps": flow_steps}]}
    if b.get("calculator"):
        import re as _re
        old = (out / "index.html").read_text(encoding="utf-8")
        labels = iter(str(it.get("label", "item")).strip().lower().replace(" ", "-") for it in b["calculator"].get("items", []))
        new = _re.sub(r'data-calculator-item', lambda m: f'id="calc-{next(labels, "item")}" data-calculator-item', old, count=len(b["calculator"].get("items", [])))
        (out / "index.html").write_text(new, encoding="utf-8")
    (out / "flows.json").write_text(json.dumps(flow, indent=2), encoding="utf-8")
    design = f"""# DESIGN.md (generated prototype brief)

Name: {name}
Kind: {kind}
Look words: {b.get('look', '')}
Headline: {b.get('headline', '')}
Conversion goal: {(b.get('cta') or {}).get('label', '')} -> {(b.get('cta') or {}).get('href', '')}
Main colour / mode: {main_hex} / {mode}
Surface / density / radius: {surface} / {density} / {radius}
Fonts: {fonts['display']} (display), {fonts['sans']} (body), {fonts['mono']} (mono)
Font reason: {fonts['reason']}
Art: {b.get('art', {}).get('prompt', '') if isinstance(b.get('art'), dict) else ''}
States: default, empty, loading, error (also hover/press/focus/disabled in components.css)
Retention: none by default; add only if the brief asks.
"""
    (out / "DESIGN.md").write_text(design, encoding="utf-8")
    print(f"scaffold: wrote {out}/index.html ({kind}); tokens: {len(checks)} contrast pairs ok", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
