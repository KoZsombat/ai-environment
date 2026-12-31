#!/usr/bin/env python3
"""Generate a neutral structural UI prototype from a user brief.

Usage:
  python3 scaffold.py --brief site.json --out prototype/ [--pwa] [--seed N]

The shell is generated from brief content only: no preset layouts, no fixed
copy and no invented sections. Sections render only when the brief supplies
their content, in a plain linear semantic document.

Brief keys (all optional; anything absent is omitted from the page):
  name, description, headline, subline, look,
  references:[{site,like,dislike}] / hates:[...] (recorded in DESIGN.md),
  main (#hex), mode (light|dark|both), surface (app|marketing),
  density (compact|comfortable|large), radius (sharp|friendly|pill),
  layout (editorial|centred|split for marketing; topbar|sidebar for app),
  features_layout (bento|grid), cta:{label,href}, secondary:{label,href}, nav:[{label,href}],
  features:[{title,body}], stats:[{value,label}], rows:[{...}],
  column_labels:{key:label}, tabs:[{name,title,body}],
  calculator:{title,subtitle,total,currency,items:[{label,amount,checked}]}, faq:[{q,a}],
  art:{prompt,palette,motifs,mood,composition,density,size,alt,seed,seeds,placement:band|hero|sidebar}
      or {file,placement,width,height,alt,source,license,origin} for a brief-supplied local asset,
  pwa (bool), seed, url,
  font_sans, font_display, font_mono, font_reason,
  order:[section keys to reorder features|stats|tabs|calculator|faq|rows].

Writes index.html, tokens.css, components.css, interactions.js, icon.svg,
favicon.svg, wordmark.svg, logo.svg, optional art-*.svg,
assets/manifest.json, manifest.webmanifest/sw.js (when pwa), flows.json and
DESIGN.md. No network, stdlib only; uses tokens.py, art.py and assets_check.py.
"""
import argparse, json, os, re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
import tokens as tok  # noqa: E402
import art as artmod  # noqa: E402
import assets_check  # noqa: E402

DEFAULT_MAIN = '#3F4A56'
DEFAULT_SECTIONS = ('features', 'stats', 'tabs', 'calculator', 'faq', 'rows')


def esc(v):
    import html
    return html.escape(str(v if v is not None else ''), quote=True)


def load(path):
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError) as e:
        print(f'scaffold: cannot read brief: {e}', file=sys.stderr)
        sys.exit(2)
    if not isinstance(data, dict):
        print('scaffold: brief must be a JSON object', file=sys.stderr)
        sys.exit(2)
    return data


def slug(value, fallback='item'):
    s = re.sub(r'[^a-z0-9]+', '-', str(value or '').lower()).strip('-')
    return s or fallback


def art_palette(colors):
    cols = [colors['bg'], colors['text'], colors['action'], colors['accent']]
    if sum(1 for c in cols if artmod.is_chromatic(c)) < 2:
        base = artmod.seeded(str(cols[1])) % 360
        cols += [artmod.hsl(base, 0.55, 0.45), artmod.hsl((base + 137.5) % 360, 0.55, 0.55)]
    return cols[:6]


def _dict_items(value):
    return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else []


def _nav_items(b):
    items = []
    for item in _dict_items(b.get('nav')):
        if str(item.get('label') or '').strip():
            items.append({'label': str(item['label']), 'href': str(item.get('href') or '#')})
    return items


def _nav_links(items, cls=''):
    out = []
    for n in items:
        c = f' class="{cls}"' if cls else ''
        out.append(f'<a{c} href="{esc(n["href"])}">{esc(n["label"])}</a>')
    return ''.join(out)


def _link_btn(item, cls):
    if not isinstance(item, dict) or not str(item.get('label') or '').strip():
        return ''
    href = str(item.get('href') or '#')
    return f'<a class="{cls}" href="{esc(href)}">{esc(item["label"])}</a>'


def _features_html(features, variant='bento'):
    items = [f for f in _dict_items(features) if str(f.get('title') or f.get('body') or '').strip()]
    if not items:
        return ''
    cards = []
    for f in items:
        title = f'<h2 class="card__title">{esc(f["title"])}</h2>' if str(f.get('title') or '').strip() else ''
        body = f'<p class="card__meta">{esc(f["body"])}</p>' if str(f.get('body') or '').strip() else ''
        cards.append(f'<article class="card">{title}{body}</article>')
    grid = 'grid-2' if str(variant).lower() == 'grid' else 'bento'
    return f'''<section class="section" id="features" aria-label="Features">
  <div class="container">
    <div class="{grid}">{''.join(cards)}</div>
  </div>
</section>'''


def _stats_grid(stats):
    items = [s for s in _dict_items(stats) if str(s.get('value') or s.get('label') or '').strip()]
    cells = []
    for s in items:
        val = f'<span class="stat__value">{esc(s["value"])}</span>' if str(s.get('value') or '').strip() else ''
        lab = f'<span class="stat__label">{esc(s["label"])}</span>' if str(s.get('label') or '').strip() else ''
        cells.append(f'<div class="stat">{val}{lab}</div>')
    return ''.join(cells)


def _stats_html(stats):
    cells = _stats_grid(stats)
    if not cells:
        return ''
    return f'''<section class="section" id="stats" aria-label="Stats">
  <div class="container">
    <div class="stat-grid">{cells}</div>
  </div>
</section>'''


def _tabs_html(tabs):
    items = [t for t in _dict_items(tabs) if str(t.get('title') or t.get('name') or t.get('body') or '').strip()]
    if not items:
        return '', []
    used = set()
    meta = []
    for i, t in enumerate(items):
        raw_name = str(t.get('name') or f'panel-{i + 1}')
        s = slug(raw_name, f'panel-{i + 1}')
        while s in used:
            s = f'{s}-{i + 1}'
        used.add(s)
        title = str(t.get('title') or t.get('name') or raw_name)
        body = str(t.get('body') or '')
        meta.append({'slug': s, 'name': raw_name, 'title': title, 'body': body})
    buttons, panels = [], []
    for i, m in enumerate(meta):
        sel = 'true' if i == 0 else 'false'
        buttons.append(f'<button type="button" class="tab" role="tab" id="tab-{esc(m["slug"])}" aria-controls="panel-{esc(m["slug"])}" aria-selected="{sel}" tabindex="{"0" if i == 0 else "-1"}">{esc(m["title"])}</button>')
        hidden = '' if i == 0 else ' hidden'
        body = f'<p>{esc(m["body"])}</p>' if m['body'].strip() else ''
        panels.append(f'<div class="state-panel" id="panel-{esc(m["slug"])}" role="tabpanel" aria-labelledby="tab-{esc(m["slug"])}" data-state-panel="{esc(m["name"])}"{hidden}>{body}</div>')
    html = f'''<section class="section" id="states" aria-label="Tabs">
  <div class="container">
    <div data-tabs>
      <div class="tabs" role="tablist" aria-label="Tabs">{''.join(buttons)}</div>
      {''.join(panels)}
    </div>
  </div>
</section>'''
    return html, meta


def _calculator_html(calc):
    if not isinstance(calc, dict):
        return '', []
    title = str(calc.get('title') or '')
    subtitle = str(calc.get('subtitle') or '')
    items = [it for it in _dict_items(calc.get('items')) if str(it.get('label') or '').strip()]
    if not (title or subtitle or items):
        return '', []
    total = float(calc.get('total') or 0)
    currency = str(calc.get('currency') or 'USD')
    used = set()
    rows, meta = [], []
    for i, it in enumerate(items):
        label = str(it['label'])
        base = slug(label, f'item-{i + 1}')
        s = base
        n = 1
        while s in used:
            n += 1
            s = f'{base}-{n}'
        used.add(s)
        amount = float(it.get('amount') or 0)
        checked = ' checked' if it.get('checked') else ''
        rows.append(
            f'<label class="check" for="calc-{esc(s)}"><input type="checkbox" id="calc-{esc(s)}" data-calculator-item data-amount="{amount:g}"{checked}>'
            f'<span>{esc(label)}</span><span class="check__amount">{esc(currency)} {amount:,.0f}</span></label>'
        )
        meta.append({'id': s, 'label': label, 'checked': bool(it.get('checked'))})
    head_parts = []
    if title:
        head_parts.append(f'<h2 id="calc-title">{esc(title)}</h2>')
    if subtitle:
        head_parts.append(f'<p class="lead">{esc(subtitle)}</p>')
    head = f'<div class="section__head">{"".join(head_parts)}</div>' if head_parts else ''
    html = f'''<section class="section" id="calculator"{' aria-labelledby="calc-title"' if title else ' aria-label="Calculator"'}>
  <div class="container">
    {head}
    <div class="calculator" data-calculator data-total="{total:g}" data-currency="{esc(currency)}">
      <div class="calculator__list">{''.join(rows)}</div>
      <div class="calculator__result">
        <output class="calculator__output" data-calculator-output aria-live="polite"></output>
        <p class="help" data-calculator-breakdown></p>
      </div>
    </div>
  </div>
</section>'''
    return html, meta


def _faq_html(faq):
    items = [it for it in _dict_items(faq) if str(it.get('q') or it.get('a') or '').strip()]
    if not items:
        return ''
    blocks = []
    for it in items:
        q = str(it.get('q') or '')
        a = str(it.get('a') or '')
        summary = f'<summary>{esc(q)}</summary>' if q.strip() else '<summary></summary>'
        body = f'<p>{esc(a)}</p>' if a.strip() else ''
        blocks.append(f'<details class="accordion-item" data-animated>{summary}<div class="accordion-body">{body}</div></details>')
    return f'''<section class="section" id="faq" aria-label="FAQ">
  <div class="container">
    <div class="accordion">{''.join(blocks)}</div>
  </div>
</section>'''


def _rows_html(rows, labels=None):
    data = [r for r in rows if isinstance(r, dict)] if isinstance(rows, list) else []
    if not data:
        return ''
    cols = []
    for r in data:
        for k in r:
            if str(k) not in cols:
                cols.append(str(k))
    if not cols:
        return ''
    labels = labels if isinstance(labels, dict) else {}
    head = ''.join(f'<th scope="col">{esc(labels.get(c) or c)}</th>' for c in cols)
    body_rows = []
    for r in data:
        cell_parts = []
        for c in cols:
            value = r.get(c, "")
            if c == 'status' and str(value).strip():
                cell_parts.append(f'<td><span class="badge">{esc(value)}</span></td>')
            else:
                cell_parts.append(f'<td>{esc(value)}</td>')
        body_rows.append(f'<tr>{"".join(cell_parts)}</tr>')
    return f'''<section class="section" id="items" aria-label="Table">
  <div class="container">
    <div class="table-wrap"><table class="data-table">
      <thead><tr>{head}</tr></thead>
      <tbody>{''.join(body_rows)}</tbody>
    </table></div>
  </div>
</section>'''


def main():
    ap = argparse.ArgumentParser(description='Generate a neutral structural UI prototype from a user brief.')
    ap.add_argument('--brief', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--pwa', action='store_true')
    ap.add_argument('--seed', default=None)
    a = ap.parse_args()
    b = load(a.brief)
    if a.seed is not None:
        b['seed'] = a.seed
    if a.pwa:
        b['pwa'] = True

    main_hex = b.get('main') or DEFAULT_MAIN
    mode = b.get('mode') or 'both'
    surface = b.get('surface') or 'app'
    density = b.get('density') or 'comfortable'
    radius = b.get('radius') or 'friendly'
    if not tok.HEX_RE.match(str(main_hex)):
        print('scaffold: main must be a hex colour', file=sys.stderr)
        return 2
    if mode not in ('light', 'dark', 'both'):
        print('scaffold: mode must be light, dark or both', file=sys.stderr)
        return 2
    if surface not in ('app', 'marketing') or density not in ('compact', 'comfortable', 'large') or radius not in ('sharp', 'friendly', 'pill'):
        print('scaffold: invalid surface/density/radius', file=sys.stderr)
        return 2
    pal = tok.build_colors(str(main_hex))
    themes = ['light', 'dark'] if mode == 'both' else [mode]
    checks = tok.report(pal, themes)
    low = [c for c in checks if not c['ok']]
    if low:
        for c in low:
            print(f'scaffold: token contrast low: {c}', file=sys.stderr)
        return 2
    fonts = {
        'sans': b.get('font_sans') or 'system-ui, sans-serif',
        'display': b.get('font_display') or b.get('font') or b.get('font_sans') or 'system-ui, sans-serif',
        'mono': b.get('font_mono') or 'ui-monospace, monospace',
        'reason': b.get('font_reason') or '',
    }

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'tokens.css').write_text(tok.tokens_css(pal, mode, surface, density, radius, fonts), encoding='utf-8')
    (out / 'components.css').write_text((SKILL / 'assets' / 'components.css').read_text(encoding='utf-8'), encoding='utf-8')
    (out / 'interactions.js').write_text((SKILL / 'assets' / 'interactions.js').read_text(encoding='utf-8'), encoding='utf-8')

    colors = pal['dark'] if mode == 'dark' else pal['light']
    art_pal = art_palette(colors)
    seed = b.get('seed', 1)
    name = str(b.get('name') or b.get('brand') or '').strip()
    brand_name = name or str(b.get('headline') or b.get('description') or b.get('look') or 'Prototype').strip()
    idea = str(b.get('look') or b.get('idea') or b.get('description') or b.get('headline') or brand_name)
    icon_data = {
        'name': brand_name,
        'idea': idea,
        'prompt': ' '.join(str(x) for x in (b.get('look'), b.get('headline'), idea) if x),
        'palette': art_pal,
        'font': fonts['display'],
        'tagline': b.get('tagline', ''),
    }
    try:
        logo_files, logo_meta = artmod.logo_bundle(icon_data, seed)
        logo_assets = logo_meta.get('assets', {})
        kinds = {'icon.svg': ('mark.svg', 'mark'), 'favicon.svg': ('favicon.svg', 'favicon'), 'wordmark.svg': ('wordmark.svg', 'wordmark'), 'logo.svg': ('logo.svg', 'logo')}
        manifest_entries = []
        for fn, (src, kind) in kinds.items():
            (out / fn).write_text(logo_files[src], encoding='utf-8')
            errs, _ = artmod.check_svg(str(out / fn), kind)
            if errs:
                print(f'scaffold: logo check failed for {fn}: {errs}', file=sys.stderr)
                return 2
            am = logo_assets.get(src, {})
            manifest_entries.append(assets_check.asset_entry(
                fn, am.get('kind', kind), am.get('source', 'procedural'),
                am.get('license', 'project-owned'), am.get('origin', f'art.py procedural {kind} (seed {seed})'),
                am.get('width', 96), am.get('height', 96), am.get('alt', f'{brand_name} {kind}')
            ))
    except Exception as e:
        print(f'scaffold: logo package failed: {e}', file=sys.stderr)
        return 2

    layout = str(b.get('layout') or '').strip().lower()
    hero_layout = layout if layout in ('editorial', 'centred', 'split') else ''
    app_layout = layout if layout in ('topbar', 'sidebar') else ''
    art_files = []
    art_html = ''
    art_metas = []
    ab = {}
    if b.get('art'):
        art_raw = b.get('art')
        ab = dict(art_raw) if isinstance(art_raw, dict) else {'prompt': str(art_raw)}
        file_ref = str(ab.get('file') or '').strip()
        if file_ref:
            src_path = Path(file_ref)
            if not src_path.is_absolute():
                src_path = Path(a.brief).resolve().parent / src_path
            src_path = src_path.resolve()
            if not src_path.is_file():
                print(f'scaffold: art file not found: {src_path}', file=sys.stderr)
                return 2
            ext = src_path.suffix.lower()
            if ext not in ('.svg', '.png', '.webp', '.jpg', '.jpeg'):
                print(f'scaffold: unsupported art file type: {ext}', file=sys.stderr)
                return 2
            fn = f'art-1{ext}'
            shutil.copyfile(src_path, out / fn)
            if ext == '.svg':
                errs, _ = artmod.check_svg(str(out / fn), 'backdrop')
                if errs:
                    print(f'scaffold: art check failed for {fn}: {errs}', file=sys.stderr)
                    return 2
            width = int(ab.get('width') or (1200 if ext == '.svg' else 0))
            height = int(ab.get('height') or (240 if ext == '.svg' else 0))
            if width <= 0 or height <= 0:
                print('scaffold: local art needs positive width and height', file=sys.stderr)
                return 2
            meta = {'width': width, 'height': height, 'alt': str(ab.get('alt') or '')}
            art_files.append(fn)
            art_metas.append((fn, meta))
            manifest_entries.append(assets_check.asset_entry(
                fn, 'backdrop', ab.get('source', 'owned'), ab.get('license', 'project-owned'),
                ab.get('origin', f'brief-supplied local asset {src_path.name}'), width, height, meta['alt']
            ))
        else:
            ab.setdefault('prompt', b.get('look') or b.get('headline') or b.get('description') or brand_name)
            ab.setdefault('palette', art_pal)
            seeds = ab.get('seeds') if isinstance(ab.get('seeds'), list) and ab.get('seeds') else [ab.get('seed', seed)]
            for i, s in enumerate(seeds):
                svg, meta = artmod.backdrop_svg(ab, str(s))
                fn = f'art-{i + 1}.svg'
                (out / fn).write_text(svg, encoding='utf-8')
                errs, _ = artmod.check_svg(str(out / fn), 'backdrop')
                if errs:
                    print(f'scaffold: art check failed for {fn}: {errs}', file=sys.stderr)
                    return 2
                art_files.append(fn)
                art_metas.append((fn, meta))
                manifest_entries.append(assets_check.asset_entry(
                    fn, 'backdrop', meta.get('source', 'procedural'), meta.get('license', 'project-owned'),
                    meta.get('origin', ''), meta.get('width', 1440), meta.get('height', 640), meta.get('alt', '')
                ))
        if art_metas:
            fn, meta = art_metas[0]
            user_alt = str(ab.get('alt') or meta.get('alt') or '').strip()
            compact = int(meta.get('height') or 0) <= 200
            art_cls = 'art-drop art-drop--compact' if compact else 'art-drop'
            size_attr = ' data-size="compact"' if compact else ''
            if user_alt:
                art_html = f'<figure class="{art_cls}" data-art data-layout="cover" data-bleed="full" data-contrast="contained"{size_attr}><img src="{esc(fn)}" alt="{esc(user_alt)}" width="{meta["width"]}" height="{meta["height"]}"></figure>'
            else:
                art_html = f'<figure class="{art_cls}" data-art data-layout="cover" data-bleed="full" data-contrast="contained"{size_attr} aria-hidden="true"><img src="{esc(fn)}" alt="" width="{meta["width"]}" height="{meta["height"]}"></figure>'

    nav_items = _nav_items(b)
    headline = str(b.get('headline') or '').strip()
    subline = str(b.get('subline') or '').strip()
    look = str(b.get('look') or '').strip()
    cta_link = _link_btn(b.get('cta'), 'btn btn-primary')
    sec_link = _link_btn(b.get('secondary'), 'btn btn-secondary')
    actions = ''.join(x for x in (cta_link, sec_link) if x)

    sections = {}
    sections['features'] = _features_html(b.get('features'), b.get('features_layout'))
    sections['stats'] = _stats_html(b.get('stats'))
    tabs_html, tabs_meta = _tabs_html(b.get('tabs'))
    sections['tabs'] = tabs_html
    calc_html, calc_meta = _calculator_html(b.get('calculator'))
    sections['calculator'] = calc_html
    sections['faq'] = _faq_html(b.get('faq'))
    sections['rows'] = _rows_html(b.get('rows'), b.get('column_labels'))
    stats_grid = _stats_grid(b.get('stats'))
    stats_in_aside = bool(stats_grid) and hero_layout == 'split'
    if stats_in_aside:
        sections.pop('stats', None)
    sections = {k: v for k, v in sections.items() if v}

    order = b.get('order') if isinstance(b.get('order'), list) else []
    seq = [x for x in order if x in sections]
    seq += [x for x in DEFAULT_SECTIONS if x in sections and x not in seq]
    body_sections = '\n'.join(sections[x] for x in seq)

    is_app = surface == 'app'
    art_placement = str(ab.get('placement') or 'band').strip().lower() if art_metas else ''
    if art_metas and (art_placement in ('hero', 'sidebar') or (hero_layout == 'split' and not stats_in_aside)):
        art_html = ''

    has_hero = bool(headline or subline or look or actions)
    parts = []
    if look:
        parts.append(f'<span class="kicker">{esc(look)}</span>')
    if headline:
        parts.append(f'<h1 id="hero-title" class="display">{esc(headline)}</h1>')
    if subline:
        parts.append(f'<p class="lead">{esc(subline)}</p>')
    if actions:
        parts.append(f'<div class="actions">{actions}</div>')
    copy = '\n    '.join(parts)
    aria = ' aria-labelledby="hero-title"' if headline else ' aria-label="Intro"'
    hero_html = ''
    app_bar_html = ''
    if has_hero:
        if is_app:
            app_parts = []
            if look:
                app_parts.append(f'<span class="kicker">{esc(look)}</span>')
            if headline:
                app_parts.append(f'<h1 id="hero-title" class="display">{esc(headline)}</h1>')
            if subline:
                app_parts.append(f'<p class="lead">{esc(subline)}</p>')
            app_copy = '\n      '.join(app_parts)
            app_actions = f'<div class="actions">{actions}</div>' if actions else ''
            if app_layout == 'topbar':
                app_bar_html = f'<section class="section" id="top"{aria}>\n  <div class="container app-bar"><div class="stack">\n      {app_copy}\n  </div>{app_actions}</div>\n</section>'
            else:
                app_bar_html = f'<div class="app-bar"><div class="stack">\n      {app_copy}\n  </div>{app_actions}</div>'
        elif hero_layout == 'split':
            aside = ''
            if stats_in_aside:
                aside = f'<aside class="panel"><div class="stat-grid">{stats_grid}</div></aside>'
            elif art_metas:
                fn, meta = art_metas[0]
                user_alt = str(ab.get('alt') or '').strip()
                if user_alt:
                    aside = f'<figure class="art-contained"><img src="{esc(fn)}" alt="{esc(user_alt)}" width="{meta["width"]}" height="{meta["height"]}"></figure>'
                else:
                    aside = f'<figure class="art-contained" aria-hidden="true"><img src="{esc(fn)}" alt="" width="{meta["width"]}" height="{meta["height"]}"></figure>'
            if aside:
                hero_html = f'<section id="top"{aria}>\n  <div class="container hero"><div class="hero__copy">\n    {copy}\n  </div>{aside}</div>\n</section>'
            else:
                hero_html = f'<section class="section" id="top"{aria}>\n  <div class="container stack">\n    {copy}\n  </div>\n</section>'
        elif hero_layout in ('editorial', 'centred'):
            hero_cls = f'hero hero--{hero_layout}'
            if art_placement == 'hero' and art_metas:
                fn, meta = art_metas[0]
                user_alt = str(ab.get('alt') or '').strip()
                if user_alt:
                    media = f'<figure class="art-bg__media"><img src="{esc(fn)}" alt="{esc(user_alt)}" width="{meta["width"]}" height="{meta["height"]}"></figure>'
                else:
                    media = f'<figure class="art-bg__media" aria-hidden="true"><img src="{esc(fn)}" alt="" width="{meta["width"]}" height="{meta["height"]}"></figure>'
                hero_html = f'<section class="{hero_cls} art-bg" id="top"{aria}>\n  {media}\n  <div class="art-bg__scrim" aria-hidden="true"></div>\n  <div class="container"><div class="hero__copy">\n    {copy}\n  </div></div>\n</section>'
            else:
                hero_html = f'<section class="{hero_cls}" id="top"{aria}>\n  <div class="container"><div class="hero__copy">\n    {copy}\n  </div></div>\n</section>'
        else:
            hero_html = f'<section class="section" id="top"{aria}>\n  <div class="container stack">\n    {copy}\n  </div>\n</section>'
    top_id = 'top' if has_hero else 'main'
    h1_fallback = '' if headline else f'<h1 class="sr-only">{esc(b.get("name") or b.get("description") or b.get("look") or "Prototype")}</h1>'

    header_html = ''
    if not (is_app and app_layout != 'topbar') and (name or nav_items):
        brand = f'<a class="brand" href="#{top_id}"><img src="icon.svg" alt="" width="40" height="40"><span>{esc(name)}</span></a>' if name else ''
        nav_html = f'<nav class="nav" aria-label="Primary">{_nav_links(nav_items)}</nav>' if nav_items else ''
        header_html = f'<header class="site-header" data-auto-hide>\n  <div class="container site-header__inner">{brand}{nav_html}</div>\n</header>'
    footer_html = ''
    if not is_app and (name or nav_items):
        fparts = []
        if name:
            fparts.append(f'<span>{esc(name)}</span>')
        if nav_items:
            fparts.append(f'<nav class="cluster" aria-label="Footer">{_nav_links(nav_items, "link-action")}</nav>')
        footer_html = f'<footer class="site-footer"><div class="container footer-grid">{"".join(fparts)}</div></footer>'

    if is_app and app_layout != 'topbar':
        side_brand = f'<a class="brand" href="#main"><img src="icon.svg" alt="" width="40" height="40"><span>{esc(name)}</span></a>' if name else ''
        side_nav = f'<nav aria-label="Primary">{_nav_links(nav_items)}</nav>' if nav_items else ''
        side_art = ''
        if art_placement == 'sidebar' and art_metas:
            fn, meta = art_metas[0]
            alt_text = str(ab.get('alt') or meta.get('alt') or '').strip()
            if alt_text:
                side_art = f'<figure class="art-contained"><img src="{esc(fn)}" alt="{esc(alt_text)}" width="{meta["width"]}" height="{meta["height"]}"></figure>'
            else:
                side_art = f'<figure class="art-contained" aria-hidden="true"><img src="{esc(fn)}" alt="" width="{meta["width"]}" height="{meta["height"]}"></figure>'
        stage_html = f'''<div class="app-shell">
  <aside class="sidebar">{side_brand}{side_nav}{side_art}</aside>
  <main id="main" class="app-main">
{h1_fallback}
{app_bar_html}
{art_html}
{body_sections}
  </main>
</div>'''
    elif is_app:
        stage_html = f'''{header_html}
<main id="main">
{h1_fallback}
{app_bar_html}
{art_html}
{body_sections}
</main>'''
    else:
        stage_html = f'''{header_html}
<main id="main">
{h1_fallback}
{hero_html}
{art_html}
{body_sections}
</main>
{footer_html}'''

    title_text = f'{name} — {headline}' if name and headline else (headline or name or str(b.get('description') or look or 'Prototype').strip())
    desc = str(b.get('description') or subline or headline or name or look or 'Prototype').strip()
    canonical = f'<link rel="canonical" href="{esc(b["url"])}">\n' if str(b.get('url') or '').strip() else ''
    pwa = bool(b.get('pwa'))
    html = f'''<!doctype html>
<html lang="en" data-sw="{'true' if pwa else 'false'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title_text)}</title>
<meta name="description" content="{esc(desc)}">
<meta property="og:title" content="{esc(title_text)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="icon.svg">
<meta name="twitter:card" content="summary">
{canonical}<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="tokens.css">
<link rel="stylesheet" href="components.css">
<script src="interactions.js" defer></script>
<style>
:focus-visible {{ outline: 2px solid var(--color-focus); outline-offset: 2px; }}
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{ transition-duration: 1ms !important; animation-duration: 1ms !important; scroll-behavior: auto !important; }}
}}
</style>
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>
{stage_html}
</body>
</html>
'''
    (out / 'index.html').write_text(html, encoding='utf-8')

    if pwa:
        manifest = {
            'name': brand_name,
            'short_name': brand_name[:12],
            'start_url': './index.html',
            'display': 'standalone',
            'background_color': colors['bg'],
            'theme_color': colors['action'],
            'icons': [{'src': 'icon.svg', 'sizes': 'any', 'type': 'image/svg+xml', 'purpose': 'any'}],
        }
        (out / 'manifest.webmanifest').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
        shell = ['index.html', 'tokens.css', 'components.css', 'interactions.js', 'icon.svg', 'favicon.svg', 'logo.svg', 'wordmark.svg', 'manifest.webmanifest'] + art_files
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
        (out / 'sw.js').write_text(sw_js, encoding='utf-8')

    flow_steps = [{'action': 'expect', 'selector': 'main', 'visible': True}]
    if tabs_meta and len(tabs_meta) >= 2:
        first, second = tabs_meta[0]['slug'], tabs_meta[1]['slug']
        flow_steps += [
            {'action': 'click', 'selector': f'#tab-{second}'},
            {'action': 'expect', 'selector': f'#panel-{second}', 'visible': True},
            {'action': 'expect', 'selector': f'#panel-{first}', 'visible': False},
            {'action': 'click', 'selector': f'#tab-{first}'},
            {'action': 'expect', 'selector': f'#panel-{first}', 'visible': True},
        ]
    if sections.get('faq'):
        flow_steps += [
            {'action': 'click', 'selector': 'details.accordion-item summary'},
            {'action': 'wait', 'ms': 320},
            {'action': 'expect', 'selector': 'details.accordion-item .accordion-body', 'visible': True},
            {'action': 'click', 'selector': 'details.accordion-item summary'},
            {'action': 'wait', 'ms': 200},
            {'action': 'expect', 'selector': 'details.accordion-item .accordion-body', 'visible': False},
        ]
    if calc_meta:
        first = calc_meta[0]
        want = not first['checked']
        flow_steps += [
            {'action': 'check', 'selector': f'#calc-{first["id"]}', 'checked': want},
            {'action': 'expect', 'selector': f'#calc-{first["id"]}', 'checked': want},
            {'action': 'check', 'selector': f'#calc-{first["id"]}', 'checked': first['checked']},
        ]
    (out / 'flows.json').write_text(json.dumps({'flows': [{'name': 'page', 'steps': flow_steps}]}, indent=2) + '\n', encoding='utf-8')

    assets_check.write_manifest(out, manifest_entries)

    style_profile = b.get('style_profile') if b.get('style_profile') in ('standard', 'strict') else 'standard'
    design_lines = [
        '# DESIGN.md (generated prototype brief)', '',
        f'style-profile: {style_profile}',
        f"Intake: {b.get('intake') or 'fast'}",
        f"Assumptions: {b.get('assumptions') or 'not recorded'}",
        f"Directions considered: {b.get('directions_considered') or 'not recorded'}",
        f"Critique: {b.get('critique') or 'not run yet'}",
    ]
    for label, value in (
        ('Name', name), ('Description', b.get('description')), ('Headline', headline), ('Subline', subline),
        ('Look words', look), ('Main colour / mode', f'{main_hex} / {mode}'),
        ('Surface / density / radius', f'{surface} / {density} / {radius}'),
        ('Fonts', f"{fonts['display']} (display), {fonts['sans']} (body), {fonts['mono']} (mono)"),
        ('Font reason', fonts['reason']), ('Order', ', '.join(seq)),
    ):
        if str(value or '').strip():
            design_lines.append(f'{label}: {value}')
    if b.get('art'):
        ab = b.get('art') if isinstance(b.get('art'), dict) else {'prompt': str(b.get('art'))}
        if ab.get('file'):
            design_lines.append(f"Art: local asset {ab.get('file')} ({ab.get('source') or 'owned'}; placement {ab.get('placement') or 'band'}; alt: {ab.get('alt') or 'none'})")
        else:
            design_lines.append(f"Art: {ab.get('prompt') or b.get('look') or b.get('headline') or brand_name} (procedural art.py; seed {ab.get('seed', seed)}; placement {ab.get('placement') or 'band'})")
    refs = b.get('references')
    if isinstance(refs, list):
        for ref in refs:
            if isinstance(ref, dict) and any(str(ref.get(k) or '').strip() for k in ('site', 'url', 'like', 'dislike')):
                bits = [str(ref.get(k) or '').strip() for k in ('site', 'url', 'like', 'dislike') if str(ref.get(k) or '').strip()]
                design_lines.append('Reference: ' + ' | '.join(bits))
    hates = b.get('hates')
    if isinstance(hates, list) and any(str(h).strip() for h in hates):
        design_lines.append('Hates: ' + ', '.join(str(h).strip() for h in hates if str(h).strip()))
    elif isinstance(hates, str) and hates.strip():
        design_lines.append('Hates: ' + hates.strip())
    design_lines.append('Assets: assets/manifest.json (checked by scripts/assets_check.py)')
    (out / 'DESIGN.md').write_text('\n'.join(design_lines) + '\n', encoding='utf-8')

    print(f'scaffold: wrote {out}/index.html; tokens: {len(checks)} contrast pairs ok; assets: {len(manifest_entries)}', file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
