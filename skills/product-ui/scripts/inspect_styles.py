#!/usr/bin/env python3
"""product-ui inspect: extract the REAL design values from a rendered page (local file or reachable URL).

Usage: python inspect_styles.py page.html|URL [--width 1440] [--json]
       python inspect_styles.py page.html|URL --taste <slug> [--out taste] [--width 1440]
Reports the most-used font families, size/weight ladders, text and background colours, radii,
shadows, spacing values, and transition durations/easings. Use it to (a) learn an existing
product's tokens in update mode, (b) measure a reference you can load, (c) check a build matches its style lock.
--taste writes a static, self-contained taste canvas at <out>/<slug>/index.html (no JS needed).
Playwright is an optional dependency: when it or a Chromium binary is missing the script prints a
skip message and exits 0 instead of failing.
"""
import argparse, collections, datetime, html, json, os, re, sys

JS = r"""
() => {
  const C = (m) => Object.entries(m).sort((a,b)=>b[1]-a[1]).slice(0,10);
  const count = () => ({});
  const fam={}, size={}, weight={}, color={}, bg={}, radius={}, shadow={}, dur={}, ease={}, pad={}, gap={}, ls={};
  const inc=(o,k)=>{ if(k===undefined||k===null||k==='') return; o[k]=(o[k]||0)+1; };
  const vis=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.display!=='none'&&s.visibility!=='hidden'};
  const els=[...document.body.querySelectorAll('*')].filter(vis);
  for (const e of els) {
    const s=getComputedStyle(e);
    const hasText=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());
    if(hasText){ inc(fam,s.fontFamily.split(',')[0].replace(/["']/g,'').trim()); inc(size,s.fontSize); inc(weight,s.fontWeight); inc(color,s.color); if(s.letterSpacing!=='normal') inc(ls,s.letterSpacing); }
    if(s.backgroundColor!=='rgba(0, 0, 0, 0)') inc(bg,s.backgroundColor);
    if(s.borderRadius!=='0px') inc(radius,s.borderRadius);
    if(s.boxShadow!=='none') inc(shadow,s.boxShadow.slice(0,70));
    s.transitionDuration.split(',').forEach(d=>{ if(d.trim()!=='0s') inc(dur,d.trim()); });
    if(s.transitionDuration!=='0s') s.transitionTimingFunction.split(/,(?![^(]*\))/).forEach(x=>inc(ease,x.trim()));
    ['paddingTop','paddingLeft'].forEach(p=>{ if(s[p]!=='0px') inc(pad,s[p]); });
    if(s.rowGap!=='normal'&&s.rowGap!=='0px') inc(gap,s.rowGap);
  }
  const root=getComputedStyle(document.documentElement);
  const tokens={}; // CSS custom properties declared on :root
  for (const sheet of document.styleSheets){ try{ for(const r of sheet.cssRules){ if(r.selectorText===':root'){ for(const p of r.style){ if(p.startsWith('--')) tokens[p]=r.style.getPropertyValue(p).trim(); } } } }catch(e){} }
  return {elements: els.length, fontFamilies:C(fam), fontSizes:C(size), fontWeights:C(weight), letterSpacing:C(ls),
          textColors:C(color), backgrounds:C(bg), radii:C(radius), shadows:C(shadow),
          paddings:C(pad), gaps:C(gap), durations:C(dur), easings:C(ease), rootTokens:Object.keys(tokens).length, tokenSample:Object.fromEntries(Object.entries(tokens).slice(0,40)),
          colorScheme: root.colorScheme, bodyBg: getComputedStyle(document.body).backgroundColor};
}
"""

TASTE_JS = r"""
() => {
  const vis = e => { const r=e.getBoundingClientRect(), s=getComputedStyle(e); return r.width>0&&r.height>0&&s.display!=='none'&&s.visibility!=='hidden'; };
  const inc = (o,k) => { if (k===undefined||k===null||k==='') return; o[k]=(o[k]||0)+1; };
  const direct = e => [...e.childNodes].filter(n=>n.nodeType===3).map(n=>n.textContent).join(' ').replace(/\s+/g,' ').trim();
  const byCount = o => Object.entries(o).sort((a,b)=>b[1]-a[1]);
  const fam={}, sizes={}, weights={}, textCols={}, bg={}, radius={}, shadow={}, dur={}, ease={}, pad={}, gap={};
  const els=[...document.body.querySelectorAll('*')].filter(vis);
  let textEls=0, textChars=0;
  for (const e of els) {
    const s=getComputedStyle(e), r=e.getBoundingClientRect();
    const t=direct(e);
    if (t) {
      textEls++; textChars+=t.length;
      const first=s.fontFamily.split(',')[0].replace(/["']/g,'').trim();
      if(!fam[first]) fam[first]={uses:0, stack:s.fontFamily, weights:{}, sizes:{}, sample:'', sampleTag:''};
      const f=fam[first]; f.uses++; inc(f.weights,s.fontWeight); inc(f.sizes,s.fontSize);
      if(!f.sample && t.length>=8){ f.sample=t.slice(0,96); f.sampleTag=e.tagName; }
      const key=s.fontSize, px=parseFloat(s.fontSize);
      let score=0;
      if(t.length>=12&&t.length<=80) score+=3; else if(t.length>=4) score+=1;
      if(/^H[1-6]$/.test(e.tagName)&&px>=24) score+=4;
      if(['P','LI','TD','TH','BUTTON','LABEL','A'].includes(e.tagName)&&px<=22) score+=2;
      if(t.length>110) score-=4;
      if(!sizes[key]) sizes[key]={size:s.fontSize, px, uses:0, weight:s.fontWeight, family:first, lineHeight:s.lineHeight, letterSpacing:s.letterSpacing, text:t.slice(0,110), tag:e.tagName, score:-99};
      const z=sizes[key]; z.uses++;
      if(score>z.score){ z.weight=s.fontWeight; z.family=first; z.lineHeight=s.lineHeight; z.letterSpacing=s.letterSpacing; z.text=t.slice(0,110); z.tag=e.tagName; z.score=score; }
      if(!textCols[s.color]) textCols[s.color]={uses:0, chars:0};
      textCols[s.color].uses++; textCols[s.color].chars+=t.length;
      inc(weights,s.fontWeight);
    }
    const bc=s.backgroundColor;
    if (bc && !/^rgba?\(\s*0\s*,\s*0\s*,\s*0\s*,\s*0\s*\)$/.test(bc) && bc!=='transparent') {
      const area=Math.max(0,r.width)*Math.max(0,r.height);
      if(!bg[bc]) bg[bc]={area:0, uses:0, tag:e.tagName};
      bg[bc].area+=area; bg[bc].uses++;
    }
    if (s.borderRadius!=='0px') inc(radius,s.borderRadius);
    if (s.boxShadow!=='none') inc(shadow,s.boxShadow);
    s.transitionDuration.split(',').forEach(d=>{ if(d.trim()!=='0s') inc(dur,d.trim()); });
    if (s.transitionDuration!=='0s') s.transitionTimingFunction.split(/,(?![^(]*\))/).forEach(x=>inc(ease,x.trim()));
    if (s.paddingTop!=='0px') inc(pad,s.paddingTop);
    if (s.paddingLeft!=='0px') inc(pad,s.paddingLeft);
    if (s.rowGap!=='normal'&&s.rowGap!=='0px') inc(gap,s.rowGap);
  }
  const bodyStyle=getComputedStyle(document.body), bodyBg=bodyStyle.backgroundColor;
  if (bodyBg && !/^rgba?\(\s*0\s*,\s*0\s*,\s*0\s*,\s*0\s*\)$/.test(bodyBg) && bodyBg!=='transparent') {
    const base=Math.max(document.documentElement.scrollHeight, innerHeight)*innerWidth;
    if(!bg[bodyBg]) bg[bodyBg]={area:0, uses:0, tag:'BODY'};
    bg[bodyBg].area+=base; bg[bodyBg].uses++; bg[bodyBg].base=true;
  }
  const rootNames=[];
  for (const sheet of document.styleSheets){ try{ for(const rr of sheet.cssRules){ if(rr.selectorText===':root'){ for(const p of rr.style){ if(p.startsWith('--')&&!rootNames.includes(p)) rootNames.push(p); } } } }catch(e){} }
  return {
    title: document.title||'', lang: document.documentElement.lang||'',
    elements: els.length, textElements: textEls, textChars,
    fonts: Object.entries(fam).map(([name,v])=>({name, uses:v.uses, stack:v.stack, sample:v.sample, sampleTag:v.sampleTag, weights:byCount(v.weights), sizes:byCount(v.sizes)})).sort((a,b)=>b.uses-a.uses),
    fontSizes: Object.values(sizes).sort((a,b)=>b.px-a.px),
    weights: byCount(weights),
    textColors: Object.entries(textCols).map(([value,v])=>({value, uses:v.uses, chars:v.chars})).sort((a,b)=>b.chars-a.chars),
    backgrounds: Object.entries(bg).map(([value,v])=>({value, area:v.area, uses:v.uses, tag:v.tag, base:!!v.base})).sort((a,b)=>b.area-a.area),
    radii: byCount(radius), shadows: byCount(shadow), paddings: byCount(pad), gaps: byCount(gap),
    durations: byCount(dur), easings: byCount(ease),
    rootTokens: rootNames.length, rootTokenNames: rootNames.slice(0,20),
    bodyBg, bodyColor: bodyStyle.color, colorScheme: bodyStyle.colorScheme,
    viewport:{w:innerWidth, h:innerHeight, scrollH:document.documentElement.scrollHeight}
  };
}
"""


def esc(v):
    return html.escape(str(v), quote=True)


def rgb_of(s):
    m = re.match(r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*([\d.]+))?\s*\)', s or '')
    if not m:
        return None
    a = float(m.group(4)) if m.group(4) is not None else 1.0
    return int(m.group(1)), int(m.group(2)), int(m.group(3)), a


def color_label(s):
    rgb = rgb_of(s)
    if not rgb:
        return s
    r, g, b, a = rgb
    if a >= 0.999:
        return '#%02X%02X%02X' % (r, g, b)
    return '#%02X%02X%02X%02X' % (r, g, b, round(a * 255))


def css_num(v):
    m = re.match(r'^\s*([\d.]+)\s*(px|rem|em|s|ms)?\s*$', str(v))
    return (float(m.group(1)), m.group(2) or 'px') if m else None


def ms_of(v):
    n = css_num(v)
    if not n:
        return None
    val, unit = n
    return val * 1000 if unit == 's' else val


def join_vals(items, limit=6):
    items = [str(x) for x in items]
    if not items:
        return 'none'
    if len(items) > limit:
        return ', '.join(items[:limit]) + f', +{len(items) - limit} more'
    return ', '.join(items)


def plural(n, word, plural_word=None):
    return f"{n} {word if n == 1 else (plural_word or word + 's')}"


def build_taste_html(d, page, slug, width):
    title = ' '.join((d.get('title') or slug).split())
    words = title.split()
    if len(words) > 6:
        title = ' '.join(words[:6])
    h1 = f'Taste: {title}'

    fonts = d.get('fonts') or []
    font_sizes = d.get('fontSizes') or []
    weights = d.get('weights') or []
    text_colors = d.get('textColors') or []
    backgrounds = d.get('backgrounds') or []
    radii = d.get('radii') or []
    shadows = d.get('shadows') or []
    paddings = d.get('paddings') or []
    gaps = d.get('gaps') or []
    durations = d.get('durations') or []
    easings = d.get('easings') or []
    bg_total = sum(float(x.get('area') or 0) for x in backgrounds) or 1.0
    text_els = max(1, int(d.get('textElements') or 0))

    flags = []
    if len(font_sizes) > 9:
        flags.append(f"{len(font_sizes)} distinct font sizes: no clear type scale")
    if len(radii) > 4:
        flags.append(f"{len(radii)} distinct radii: more than four")
    if len(weights) > 3:
        flags.append('more than three font weights in use')
    if len(fonts) > 2:
        flags.append('more than two font families')

    size_list = [x.get('size', '') for x in font_sizes]
    dominant_bg = backgrounds[0] if backgrounds else None
    dom_share = round(100.0 * float(dominant_bg.get('area') or 0) / bg_total) if dominant_bg else 0
    most_used_size = max(font_sizes, key=lambda x: x.get('uses') or 0) if font_sizes else None
    body_px = most_used_size.get('px') if most_used_size else None
    density = 'compact' if body_px and body_px <= 14 else ('comfortable' if body_px and body_px <= 16 else 'large')
    weight_list = [w for w, _ in weights]
    font_names = [f['name'] for f in fonts]

    rules = []
    if font_sizes:
        rules.append(f"Type: {plural(len(font_sizes), 'size step')}, {min(x['px'] for x in font_sizes):g} to {max(x['px'] for x in font_sizes):g}px; most-used size {body_px:g}px.")
    else:
        rules.append('Type: no text sizes measured.')
    rules.append(f"Families and weights: {join_vals(font_names, 4)}; weights {join_vals(weight_list, 5)}.")
    if dominant_bg:
        rules.append(f"Colour: body background {d.get('bodyBg')}, body text {d.get('bodyColor')}; {len(text_colors)} text colours and {len(backgrounds)} background fills. Dominant fill covers {dom_share}% of sampled fill area.")
    else:
        rules.append(f"Colour: body background {d.get('bodyBg')}, body text {d.get('bodyColor')}; {len(text_colors)} text colours, no filled backgrounds measured.")
    rules.append(f"Shape: radii {join_vals([v for v, _ in radii], 6)}; {len(shadows)} unique shadows.")
    rules.append(f"Spacing: paddings {join_vals([v for v, _ in paddings], 5)}; gaps {join_vals([v for v, _ in gaps], 4)}.")
    rules.append(f"Motion: durations {join_vals([v for v, _ in durations], 5)}; easings {join_vals([v for v, _ in easings], 3)}.")

    feels = [
        f"Base text is {body_px:g}px ({density}) on {d.get('textElements', 0)} text elements across {d.get('elements', 0)} visible elements." if body_px else f"{d.get('textElements', 0)} text elements across {d.get('elements', 0)} visible elements.",
        f"{plural(len(fonts), 'font family', 'font families')}, {plural(len(weights), 'weight')} and {plural(len(font_sizes), 'size step')} carry all copy.",
        f"{plural(len(backgrounds), 'background fill')} and {plural(len(text_colors), 'text colour')}; the dominant fill covers {dom_share}% of sampled fill area.",
        f"Shape and motion: {plural(len(radii), 'radius', 'radii')}, {plural(len(shadows), 'unique shadow')}, {plural(len(durations), 'duration')} and {plural(len(easings), 'easing')}. Color scheme: {d.get('colorScheme')}.",
    ]

    swaps = [
        f"Swap the measured families ({join_vals(font_names, 4)}) for licensed or system fonts, then re-check the size and weight ladder.",
        'Swap the palette for one main plus a derived accent from scripts/tokens.py; treat measured shares as rhythm evidence, not values to clone.',
        'Replace source copy and layout with the new product\'s real copy and a new composition plan from the brief; nothing in this canvas is a skeleton.',
        'Compress during the swap where the source exceeds house limits: family max 2, weights max 3, radii max 4, UI sizes max 5 plus up to 3 display sizes.',
    ]

    avoid = [
        'Never copy the source layout, logo, imagery, fonts, or copy; this canvas records measurements only.',
        'Do not reuse measured colours as a token file; re-derive tokens and verify contrast.',
    ]
    if flags:
        avoid.extend(f'Source measurement flag: {f}.' for f in flags)
    else:
        avoid.append('No measured scale violations: families, weights, sizes and radii stay inside house limits.')
    avoid.append('Do not blend this reference with a second primary style reference; one reference leads.')

    # Root tokens: artifact chrome first, then measured values (colours/Fonts/sizes live here so
    # the page body stays free of raw hex and literal px font sizes).
    root = [
        'color-scheme: light',
        '--paper: #F5F3EC',
        '--panel: #FCFBF7',
        '--ink: #1D1B17',
        '--muted: #625E54',
        '--rule: #D7D2C4',
        '--rule-strong: #B9B3A3',
        '--accent: #2C5A82',
        '--on-accent: #FCFBF7',
        '--sans: system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif',
        '--mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace',
        '--r-sm: 3px',
        '--r-md: 6px',
        '--r-pill: 999px',
    ]
    extra_css = []

    for i, f in enumerate(fonts):
        stack = f.get('stack') or f['name']
        root.append(f'--m-stack-{i}: {stack}')
        extra_css.append(f'.fn{i}{{font-family:var(--m-stack-{i})}}')
    font_stack = {f['name']: f.get('stack') or f['name'] for f in fonts}

    color_entries = []
    ci = 0
    for b in backgrounds:
        label = color_label(b['value'])
        root.append(f'--m-color-{ci}: {b["value"]}')
        root.append(f'--m-label-{ci}: {json.dumps(label)}')
        extra_css.append(f'.cl{ci}{{background:var(--m-color-{ci})}}')
        extra_css.append(f'.hx{ci}::after{{content:var(--m-label-{ci})}}')
        share = round(100.0 * float(b.get('area') or 0) / bg_total)
        base = 'body base, ' if b.get('base') else ''
        meta = f"{share}% of sampled fill area, {b.get('uses', 0)} uses, {base}{b.get('tag', '')}".strip()
        color_entries.append((ci, b, meta, 'Background fill'))
        ci += 1

    text_total_chars = sum(int(c.get('chars') or 0) for c in text_colors) or 1
    text_entries = []
    for c in text_colors:
        label = color_label(c['value'])
        root.append(f'--m-color-{ci}: {c["value"]}')
        root.append(f'--m-label-{ci}: {json.dumps(label)}')
        extra_css.append(f'.cl{ci}{{background:var(--m-color-{ci})}}')
        extra_css.append(f'.hx{ci}::after{{content:var(--m-label-{ci})}}')
        el_share = round(100.0 * (c.get('uses') or 0) / text_els)
        char_share = round(100.0 * (c.get('chars') or 0) / text_total_chars)
        meta = f"{el_share}% of text nodes, {char_share}% of text characters, {c.get('uses', 0)} uses"
        text_entries.append((ci, c, meta, 'Text colour'))
        ci += 1

    for i, s in enumerate(font_sizes):
        root.append(f'--m-size-{i}: {s["size"]}')
        stack = font_stack.get(s.get('family'), 'var(--sans)')
        root.append(f'--m-sfamily-{i}: {stack}')
        ls = '' if s.get('letterSpacing') in (None, 'normal') else f'letter-spacing:{esc(s["letterSpacing"])};'
        extra_css.append(
            f'.ts{i}{{font-size:var(--m-size-{i});font-weight:{esc(s.get("weight", 400))};'
            f'line-height:{esc(s.get("lineHeight", "normal"))};{ls}font-family:var(--m-sfamily-{i})}}'
        )

    for i, (v, _) in enumerate(paddings[:8]):
        n = css_num(v)
        px = min(n[0], 96) if n else 0
        root.append(f'--m-padw-{i}: {px:g}px')
    for i, (v, _) in enumerate(gaps[:6]):
        n = css_num(v)
        px = min(n[0], 96) if n else 0
        root.append(f'--m-gapw-{i}: {px:g}px')
    for i, (v, _) in enumerate(radii[:6]):
        root.append(f'--m-rad-{i}: {v}')
        extra_css.append(f'.rb{i}{{border-radius:var(--m-rad-{i})}}')
    for i, (v, _) in enumerate(shadows[:3]):
        root.append(f'--m-shadow-{i}: {v}')
        extra_css.append(f'.sb{i}{{box-shadow:var(--m-shadow-{i})}}')
    for i, (v, _) in enumerate(durations[:8]):
        ms = ms_of(v) or 0
        width_px = min(max(ms, 3), 96)
        root.append(f'--m-durw-{i}: {width_px:g}px')

    motion_preview = bool(durations and easings)
    if motion_preview:
        root.append(f'--m-motion-dur: {durations[0][0]}')
        root.append(f'--m-motion-ease: {easings[0][0]}')

    css = '\n'.join(extra_css) + '\n'

    def swatches_html(entries):
        out = []
        for idx, _item, meta, role in entries:
            out.append(
                f'<article class="swatch"><div class="chip cl{idx}" aria-hidden="true"></div>'
                f'<div class="swatch-body"><p class="hex hx{idx}"></p>'
                f'<p class="meta">{esc(role)}. {esc(meta)}</p></div></article>'
            )
        return '\n'.join(out)

    font_html = []
    for i, f in enumerate(fonts):
        ws = [w for w, _ in (f.get('weights') or [])][:3]
        szs = [s for s, _ in (f.get('sizes') or [])]
        sample = f.get('sample') or 'No text sample found for this family.'
        spec_rows = []
        for w in ws or ['400']:
            spec_rows.append(
                f'<div class="spec-row"><span class="spec-w">weight {esc(w)}</span>'
                f'<p class="spec fn{i}" style="font-weight:{esc(w)}">{esc(sample)}</p></div>'
            )
        font_html.append(
            f'<article class="font-card"><h3 class="font-name fn{i}">{esc(f["name"])}</h3>'
            f'<p class="meta">Used by {f.get("uses", 0)} text elements. Sizes: {esc(join_vals(szs, 6))}. '
            f'Stack: {esc(f.get("stack") or f["name"])}</p>'
            f'{"".join(spec_rows)}</article>'
        )
    if not font_html:
        font_html.append('<p class="lede">No text families measured.</p>')

    type_html = []
    for i, s in enumerate(font_sizes):
        meta = f'{esc(s.get("size", ""))} / weight {esc(s.get("weight", ""))} / line-height {esc(s.get("lineHeight", ""))} / {s.get("uses", 0)} uses / {esc(s.get("tag", ""))}'
        type_html.append(
            f'<div class="type-row"><p class="type-meta">{meta}</p>'
            f'<p class="type-sample ts{i}">{esc(s.get("text", ""))}</p></div>'
        )
    if not type_html:
        type_html.append('<p class="lede">No type samples measured.</p>')

    pad_html = [f'<li class="space-row"><span>{esc(v)}</span><span class="space-track"><span class="bar" style="width:var(--m-padw-{i})"></span></span><span>{n} uses</span></li>' for i, (v, n) in enumerate(paddings[:8])]
    gap_html = [f'<li class="space-row"><span>{esc(v)}</span><span class="space-track"><span class="bar" style="width:var(--m-gapw-{i})"></span></span><span>{n} uses</span></li>' for i, (v, n) in enumerate(gaps[:6])]
    radii_html = [f'<div class="rad-cell"><span class="rad-box rb{i}"></span><span>{esc(v)}</span><span class="meta">{n} uses</span></div>' for i, (v, n) in enumerate(radii[:6])]
    shadows_html = [f'<div class="shadow-cell"><span class="shadow-box sb{i}"></span><p class="meta">{esc(v)}</p></div>' for i, (v, _n) in enumerate(shadows[:3])]
    dur_html = [f'<li class="space-row"><span>{esc(v)}</span><span class="space-track"><span class="bar bar-alt" style="width:var(--m-durw-{i})"></span></span><span>{n} uses</span></li>' for i, (v, n) in enumerate(durations[:8])]
    ease_html = [f'<span class="chip-label">{esc(v)} ({n})</span>' for v, n in easings[:8]]

    motion_block = ''
    if motion_preview:
        motion_block = (
            '<div class="motion-demo"><p class="meta">Hover preview combining the most-used duration '
            f'({esc(durations[0][0])}) and easing ({esc(easings[0][0])}); the source may pair them differently.</p>'
            '<div class="motion-track"><span class="motion-dot"></span></div></div>'
        )

    source_name = page if page.startswith('http') else page
    today = datetime.date.today().isoformat()
    scheme = d.get('colorScheme') or 'not declared'
    vp = d.get('viewport') or {}

    style_block = TASTE_CSS_TEMPLATE.format(root='; '.join(root)) + '\n' + css
    page_html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="description" content="Static taste canvas measuring palette, fonts, type scale, spacing, radii and motion from a reference page.">
<title>Taste canvas: {esc(slug)}</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%231D1B17'/%3E%3Cpath d='M8 9h16v5H8zM8 17h10v5H8z' fill='%23F5F3EC'/%3E%3C/svg%3E">
<style>
{style_block}
</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<main id="main" class="wrap">
<header class="mast">
<p class="kicker">Taste canvas / {esc(slug)}</p>
<h1>{esc(h1)}</h1>
<p class="source">Source: {esc(source_name)} ({esc(d.get('title') or slug)}). Measured at {width} x 900 viewport, document height {vp.get('scrollH', 'n/a')}px, on {today} with scripts/inspect_styles.py. Language: {esc(d.get('lang') or 'unset')}. Color scheme: {esc(scheme)}. {d.get('rootTokens', 0)} :root tokens: {esc(join_vals(d.get('rootTokenNames') or [], 8))}.</p>
<p class="warning"><strong>Anti-copy.</strong> This is a measurement study, not a template. Never reuse the source layout, logo, imagery, copy, fonts or exact palette. Rebuild in original code with new content and a new composition; tokens below feed STYLE.md, never a clone.</p>
<div class="header-grid">
<article class="hcard"><h2 class="hcard-title">Rules</h2><ul>{''.join(f'<li>{esc(x)}</li>' for x in rules)}</ul></article>
<article class="hcard"><h2 class="hcard-title">Feels</h2><ul>{''.join(f'<li>{esc(x)}</li>' for x in feels)}</ul></article>
<article class="hcard"><h2 class="hcard-title">Swaps</h2><ul>{''.join(f'<li>{esc(x)}</li>' for x in swaps)}</ul></article>
<article class="hcard"><h2 class="hcard-title">Avoid</h2><ul>{''.join(f'<li>{esc(x)}</li>' for x in avoid)}</ul></article>
</div>
</header>

<section aria-labelledby="palette-title">
<div class="sec-head"><h2 id="palette-title">Palette</h2><span class="tag">measured computed colours</span></div>
<p class="lede">Value labels come from computed styles. Background share is sampled fill area (bounding boxes, body base included); text share is count of direct-text elements. Shares are hints, not design intent.</p>
<h3>Background fills</h3>
<div class="swatches">{swatches_html(color_entries)}</div>
<h3>Text colours</h3>
<div class="swatches">{swatches_html(text_entries)}</div>
</section>

<section aria-labelledby="fonts-title">
<div class="sec-head"><h2 id="fonts-title">Fonts</h2><span class="tag">{plural(len(fonts), 'family', 'families')}</span></div>
<p class="lede">Specimens use the measured stack. Font files are not embedded: a missing family falls back to the next local font.</p>
<div class="font-grid">{''.join(font_html)}</div>
</section>

<section aria-labelledby="type-title">
<div class="sec-head"><h2 id="type-title">Type scale</h2><span class="tag">{plural(len(font_sizes), 'measured size')}</span></div>
<p class="lede">Each step is set in real text sampled from the page at its computed size, weight and line-height.</p>
<div class="type-list">{''.join(type_html)}</div>
</section>

<section aria-labelledby="shape-title">
<div class="sec-head"><h2 id="shape-title">Spacing, radii and depth</h2><span class="tag">literal computed values</span></div>
<p class="lede">Padding, gap, radius and shadow values are measured from visible elements. Bar lengths are capped at 96px for display.</p>
<div class="space-grid">
<div class="panel"><h3>Padding</h3><ul class="space-list">{''.join(pad_html) or '<li class="meta">No padding measured.</li>'}</ul></div>
<div class="panel"><h3>Gaps</h3><ul class="space-list">{''.join(gap_html) or '<li class="meta">No gaps measured.</li>'}</ul></div>
</div>
<h3>Radii</h3>
<div class="radii-row">{''.join(radii_html) or '<p class="meta">No radii measured.</p>'}</div>
<h3>Shadows</h3>
<div class="shadow-list">{''.join(shadows_html) or '<p class="meta">No shadows measured.</p>'}</div>
</section>

<section aria-labelledby="motion-title">
<div class="sec-head"><h2 id="motion-title">Motion</h2><span class="tag">{plural(len(durations), 'duration')}, {plural(len(easings), 'easing')}</span></div>
<p class="lede">Durations and easings are counted separately from computed transition values; bar lengths are capped at 96px.</p>
<h3>Durations</h3>
<ul class="space-list">{''.join(dur_html) or '<li class="meta">No transitions measured.</li>'}</ul>
<h3>Easings</h3>
<div class="motion-chips">{''.join(ease_html) or '<span class="meta">No easings measured.</span>'}</div>
{motion_block}
</section>

<footer class="foot">Static taste canvas generated by product-ui/scripts/inspect_styles.py --taste. Measurements only; author the signature, key elements and application pieces in original code, then feed chosen values into STYLE.md.</footer>
</main>
</body>
</html>
"""
    return page_html


TASTE_CSS_TEMPLATE = """:root{{{root}}}
*,*::before,*::after{{box-sizing:border-box}}
html{{-webkit-text-size-adjust:100%}}
body{{margin:0;background:var(--paper);color:var(--ink);font-family:var(--sans);font-size:1rem;line-height:1.5;-webkit-font-smoothing:antialiased}}
h1,h2,h3,p,ul{{margin:0}}
ul{{list-style:none;padding:0}}
strong{{font-weight:600}}
a{{color:inherit}}
:focus-visible{{outline:2px solid var(--accent);outline-offset:2px;border-radius:var(--r-sm)}}
.skip{{position:fixed;left:1rem;top:-5rem;z-index:20;display:inline-flex;align-items:center;min-height:2.75rem;padding:0 .75rem;background:var(--ink);color:var(--paper);text-decoration:none;font-size:.875rem;border-radius:var(--r-sm)}}
.skip:focus{{top:1rem}}
.wrap{{max-width:75rem;margin:0 auto;padding:1.5rem 1.25rem 3rem}}
.mast{{border-top:2px solid var(--ink);padding-top:1rem;margin-bottom:2rem}}
.kicker{{font-family:var(--mono);font-size:.75rem;letter-spacing:.04em;color:var(--muted);margin-bottom:.5rem}}
h1{{font-size:clamp(1.75rem,3vw,2.5rem);line-height:1.1;letter-spacing:-.02em;margin-bottom:.75rem;overflow-wrap:anywhere}}
.source{{font-family:var(--mono);font-size:.75rem;line-height:1.6;color:var(--muted);margin-bottom:.5rem;overflow-wrap:anywhere}}
.warning{{border-left:.25rem solid var(--accent);background:var(--panel);padding:.75rem 1rem;font-size:.875rem;margin:1rem 0 1.25rem;overflow-wrap:anywhere}}
.header-grid{{display:grid;gap:1px;background:var(--rule);border:1px solid var(--rule);border-radius:var(--r-md);overflow:hidden;grid-template-columns:1fr}}
.hcard{{background:var(--panel);padding:1rem 1.125rem}}
.hcard-title{{font-family:var(--mono);font-size:.75rem;font-weight:600;letter-spacing:.04em;color:var(--accent);margin-bottom:.5rem}}
.hcard ul{{padding-left:1.1rem;list-style:disc}}
.hcard li{{font-size:.875rem;line-height:1.45;margin-bottom:.35rem;overflow-wrap:anywhere}}
section{{border-top:1px solid var(--rule-strong);padding-top:1.25rem;margin-top:2rem}}
.sec-head{{display:flex;flex-wrap:wrap;align-items:baseline;gap:.35rem .9rem;margin-bottom:.4rem}}
h2{{font-size:1.5rem;line-height:1.2;letter-spacing:-.01em}}
.tag{{font-family:var(--mono);font-size:.75rem;color:var(--muted)}}
.lede{{max-width:70ch;font-size:.9375rem;color:var(--muted);margin-bottom:1rem}}
h3{{font-size:.875rem;font-weight:600;margin:1.25rem 0 .5rem}}
.swatches{{display:grid;gap:.75rem;grid-template-columns:repeat(2,minmax(0,1fr))}}
.swatch{{border:1px solid var(--rule);background:var(--panel);border-radius:var(--r-md);overflow:hidden}}
.chip{{height:4.5rem;border-bottom:1px solid var(--rule)}}
.swatch-body{{padding:.6rem .75rem}}
.hex{{font-family:var(--mono);font-size:.75rem;overflow-wrap:anywhere}}
.meta{{font-family:var(--mono);font-size:.75rem;line-height:1.45;color:var(--muted);margin-top:.25rem;overflow-wrap:anywhere}}
.font-grid{{display:grid;gap:1rem;grid-template-columns:1fr}}
.font-card{{border:1px solid var(--rule);background:var(--panel);border-radius:var(--r-md);padding:1rem}}
.font-name{{font-size:1.5rem;line-height:1.2;margin:0 0 .35rem;overflow-wrap:anywhere}}
.spec-row{{border-top:1px solid var(--rule);padding-top:.6rem;margin-top:.6rem}}
.spec-w{{display:block;font-family:var(--mono);font-size:.75rem;color:var(--muted);margin-bottom:.2rem}}
.spec{{font-size:1.25rem;line-height:1.35;overflow-wrap:anywhere}}
.type-list{{border:1px solid var(--rule);background:var(--panel);border-radius:var(--r-md);overflow:hidden}}
.type-row{{padding:1rem;border-top:1px solid var(--rule);display:grid;gap:.45rem}}
.type-row:first-child{{border-top:0}}
.type-meta{{font-family:var(--mono);font-size:.75rem;color:var(--muted);overflow-wrap:anywhere}}
.type-sample{{margin:0;overflow-wrap:anywhere;min-width:0}}
.space-grid{{display:grid;gap:1rem;grid-template-columns:1fr}}
.panel{{border:1px solid var(--rule);background:var(--panel);border-radius:var(--r-md);padding:1rem}}
.space-list{{display:grid;gap:.15rem}}
.space-row{{display:grid;grid-template-columns:4.25rem 1fr 3.5rem;align-items:center;gap:.5rem;padding:.2rem 0;font-family:var(--mono);font-size:.75rem}}
.space-track{{height:.5rem;display:flex;align-items:center;min-width:0}}
.bar{{display:block;height:.5rem;background:var(--accent);border-radius:var(--r-sm)}}
.bar-alt{{background:var(--ink)}}
.radii-row{{display:flex;flex-wrap:wrap;gap:.75rem}}
.rad-cell{{display:grid;gap:.3rem;justify-items:center;font-family:var(--mono);font-size:.75rem}}
.rad-box{{display:block;width:4.5rem;height:2.75rem;background:var(--accent);border:1px solid var(--rule-strong)}}
.shadow-list{{display:grid;gap:1rem;grid-template-columns:1fr}}
.shadow-cell{{display:grid;gap:.5rem}}
.shadow-box{{display:block;height:3.5rem;background:var(--panel);border-radius:var(--r-md);margin:.25rem}}
.motion-chips{{display:flex;flex-wrap:wrap;gap:.5rem}}
.chip-label{{font-family:var(--mono);font-size:.75rem;border:1px solid var(--rule);border-radius:var(--r-pill);padding:.25rem .6rem;background:var(--panel);overflow-wrap:anywhere}}
.motion-demo{{margin-top:1.25rem}}
.motion-track{{margin-top:.5rem;height:2.75rem;border-radius:var(--r-md);background:var(--panel);border:1px solid var(--rule);display:flex;align-items:center;padding:0 .5rem;overflow:hidden}}
.motion-dot{{display:block;width:1.25rem;height:1.25rem;border-radius:var(--r-pill);background:var(--accent);transition:transform var(--m-motion-dur) var(--m-motion-ease)}}
.motion-track:hover .motion-dot{{transform:translateX(2.5rem)}}
.foot{{border-top:1px solid var(--rule-strong);margin-top:2.5rem;padding-top:1rem;font-family:var(--mono);font-size:.75rem;line-height:1.5;color:var(--muted)}}
@media (min-width:40rem){{.swatches{{grid-template-columns:repeat(4,minmax(0,1fr))}}}}
@media (min-width:48rem){{.wrap{{padding:2rem 2.5rem 4rem}}.header-grid{{grid-template-columns:repeat(2,minmax(0,1fr))}}.font-grid{{grid-template-columns:repeat(2,minmax(0,1fr))}}.space-grid{{grid-template-columns:repeat(2,minmax(0,1fr))}}.shadow-list{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media (prefers-reduced-motion:reduce){{.motion-dot{{transition:none}}.motion-track:hover .motion-dot{{transform:none}}}}
"""

def skip(message):
    print(f"inspect_styles: skipped ({message}); install Playwright or Chrome to audit a rendered page", file=sys.stderr)
    return 0


def main():
    ap=argparse.ArgumentParser(); ap.add_argument('page'); ap.add_argument('--width',type=int,default=1440); ap.add_argument('--json',action='store_true')
    ap.add_argument('--taste', metavar='SLUG', help='write a static taste canvas to <out>/<slug>/index.html')
    ap.add_argument('--out', metavar='DIR', default='taste', help='output root for --taste (default: taste)')
    a=ap.parse_args()
    url=a.page if a.page.startswith('http') else 'file://'+os.path.abspath(a.page)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return skip('Playwright is not installed')
    try:
        with sync_playwright() as p:
            try:
                b=p.chromium.launch()
            except Exception:
                chrome=next((x for x in [os.environ.get('CHROME_PATH'), '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'] if x and os.path.exists(x)), None)
                if not chrome: raise
                b=p.chromium.launch(executable_path=chrome)
            pg=b.new_page(viewport={'width':a.width,'height':900}); pg.goto(url,wait_until='load'); pg.wait_for_timeout(300)
            r=pg.evaluate(JS)
            taste=None
            if a.taste: taste=pg.evaluate(TASTE_JS)
            b.close()
    except Exception as e:
        return skip(f'Chromium unavailable: {type(e).__name__}: {e}')
    if a.taste:
        slug=re.sub(r'[^A-Za-z0-9._-]+','-',a.taste).strip('.-')
        if not slug:
            ap.error('--taste slug must contain letters, digits, dot, dash or underscore')
        out_dir=os.path.join(a.out, slug)
        os.makedirs(out_dir, exist_ok=True)
        out_path=os.path.join(out_dir, 'index.html')
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(build_taste_html(taste, a.page, slug, a.width))
        print(f"wrote {out_path}", file=sys.stderr if a.json else sys.stdout)
    if a.json: print(json.dumps(r,indent=2)); return
    if a.taste: return
    print(f"{r['elements']} visible elements, {r['rootTokens']} :root tokens, body bg {r['bodyBg']}")
    for k in ['fontFamilies','fontSizes','fontWeights','letterSpacing','textColors','backgrounds','radii','shadows','paddings','gaps','durations','easings']:
        print(f"\n{k}:"); [print(f"  {n:>4}  {v}") for v,n in r[k]]
    flags=[]
    if len(r['fontSizes'])>9: flags.append(f"{len(r['fontSizes'])}+ distinct font sizes: no clear type scale")
    if len(r['radii'])>4: flags.append(f"{len(r['radii'])}+ distinct radii: more than four")
    if len({w for w,_ in r['fontWeights']})>3: flags.append('more than three font weights in use')
    if len(r['fontFamilies'])>2: flags.append('more than two font families')
    if flags: print('\nflags:'); [print('  - '+f) for f in flags]

if __name__=='__main__': main()
