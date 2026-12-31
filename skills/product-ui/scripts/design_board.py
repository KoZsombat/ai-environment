#!/usr/bin/env python3
"""Generate three genuinely different structural directions for one brief.

Usage:
  python3 design_board.py --brief site.json --out directions/

No fixed variant list: three directions are derived from the brief content,
palette and a content hash, differing in structural order, density, corner
radius, seed and procedural art composition. Each subfolder contains a runnable
prototype plus tokens and manifest; directions.html and design.json record the
options with neutral labels and computed rationale.
"""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
import tokens as tok  # noqa: E402
import art as artmod  # noqa: E402

DENSITIES = ['compact', 'comfortable', 'large']
RADII = ['sharp', 'friendly', 'pill']
SECTIONS = ('features', 'stats', 'tabs', 'calculator', 'faq', 'rows')


def _present_sections(brief):
    present = []
    for key in SECTIONS:
        value = brief.get(key)
        if key == 'calculator':
            if isinstance(value, dict) and any(str(value.get(k) or '').strip() for k in ('title', 'subtitle', 'items')):
                present.append(key)
        elif key == 'rows':
            if isinstance(value, list) and any(isinstance(r, dict) and r for r in value):
                present.append(key)
        elif isinstance(value, list) and any(isinstance(x, dict) and any(str(x.get(k) or '').strip() for k in x) for x in value):
            present.append(key)
    return present


def _art_palette(colors):
    cols = [colors['bg'], colors['text'], colors['action'], colors['accent']]
    if sum(1 for c in cols if artmod.is_chromatic(c)) < 2:
        base = artmod.seeded(str(cols[1])) % 360
        cols += [artmod.hsl(base, 0.55, 0.45), artmod.hsl((base + 137.5) % 360, 0.55, 0.55)]
    return cols[:6]


def main():
    ap = argparse.ArgumentParser(description='Generate three structural direction prototypes from a brief.')
    ap.add_argument('--brief', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    try:
        brief = json.loads(Path(a.brief).read_text(encoding='utf-8'))
    except (OSError, ValueError) as e:
        print(f'design_board: cannot read brief: {e}', file=sys.stderr)
        return 2
    if not isinstance(brief, dict):
        print('design_board: brief must be a JSON object', file=sys.stderr)
        return 2
    main_hex = brief.get('main', '#3F4A56')
    if not tok.HEX_RE.match(str(main_hex)):
        print('design_board: main must be a hex colour', file=sys.stderr)
        return 2
    pal = tok.build_colors(str(main_hex))
    colors = pal['dark'] if brief.get('mode') == 'dark' else pal['light']
    base_pal = _art_palette(colors)
    digest = hashlib.sha256(json.dumps(brief, sort_keys=True, default=str).encode('utf-8')).hexdigest()
    base = int(digest[:12], 16)
    present = _present_sections(brief)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    made = []
    for i in range(3):
        density = DENSITIES[((base % 3) + i) % 3]
        radius = RADII[(((base // 3) % 3) + i) % 3]
        seed = (base + i * 7919) % 100000 + 1
        comp = f'sig-{(base + i * 37) % 997:03d}'
        order = present[i % len(present):] + present[:i % len(present)] if present else []
        b = json.loads(json.dumps(brief))
        b['density'] = density
        b['radius'] = radius
        b['seed'] = seed
        if order:
            b['order'] = order
        art = b.get('art') if isinstance(b.get('art'), dict) else {}
        art = dict(art)
        art.setdefault('prompt', b.get('look') or b.get('headline') or b.get('description') or b.get('name') or 'procedural backdrop')
        art.setdefault('palette', base_pal)
        art['composition'] = comp
        art['seed'] = seed
        b['art'] = art
        why_parts = [f'{density} density', f'{radius} corner radius', f'art seed {seed} with composition {comp}']
        if len(order) > 1:
            why_parts.append('section order ' + ' -> '.join(order))
        if b.get('surface'):
            why_parts.append(f"surface {b['surface']}")
        why = '; '.join(why_parts) + '.'
        label = f'Direction {i + 1}'
        d = out / f'direction-{i + 1}'
        d.mkdir(parents=True, exist_ok=True)
        vf = d / 'brief.json'
        vf.write_text(json.dumps(b, indent=2) + '\n', encoding='utf-8')
        res = subprocess.run([sys.executable, str(HERE / 'scaffold.py'), '--brief', str(vf), '--out', str(d)], capture_output=True, text=True)
        if res.returncode != 0:
            print(f'design_board: scaffold failed for {label}: {res.stderr[-500:]}', file=sys.stderr)
            return 2
        made.append({
            'id': f'direction-{i + 1}',
            'label': label,
            'why': why,
            'params': {'density': density, 'radius': radius, 'seed': seed, 'composition': comp, 'order': order},
            'dir': d.name,
            'index': f'{d.name}/index.html',
        })
    (out / 'design.json').write_text(json.dumps({'brief': brief, 'directions': made}, indent=2) + '\n', encoding='utf-8')
    brief_name = str(brief.get('name') or brief.get('headline') or 'Brief')
    cards = ''.join(
        f'<article><h2><a href="{m["index"]}">{m["label"]}</a></h2><p>{m["why"]}</p>'
        f'<p class="meta">density={m["params"]["density"]}, radius={m["params"]["radius"]}, seed={m["params"]["seed"]}, order={", ".join(m["params"]["order"]) or "default"}</p></article>'
        for m in made
    )
    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Directions — {brief_name}</title>
<meta name="description" content="Three generated structural direction prototypes for {brief_name}.">
<meta property="og:title" content="Directions — {brief_name}">
<meta property="og:description" content="Three generated structural direction prototypes.">
<meta property="og:image" content="direction-1/icon.svg">
<meta name="twitter:card" content="summary">
<link rel="stylesheet" href="direction-1/tokens.css">
<style>
body{{margin:0;padding:32px;font-family:var(--font-sans);background:var(--color-bg);color:var(--color-text);line-height:var(--leading-body)}}
main{{max-width:var(--content-max);margin:auto;display:grid;gap:24px}}
nav{{display:flex;flex-wrap:wrap;gap:16px}}
nav a{{min-height:44px;display:inline-flex;align-items:center;padding:0 16px;border:1px solid var(--color-line-strong);border-radius:var(--radius);color:inherit;text-decoration:underline;text-underline-offset:3px}}
article{{padding:24px;border:1px solid var(--color-line);border-radius:var(--radius);background:var(--color-surface)}}
article a{{display:inline-flex;align-items:center;min-height:44px}}
h1{{font-size:var(--text-2xl,var(--text-xl))}}h2{{font-size:var(--text-lg)}}p{{max-width:var(--reading-max)}}
.meta{{font-size:var(--text-sm);color:var(--color-text-muted)}}
@media(prefers-reduced-motion:reduce){{*{{transition-duration:1ms !important;animation-duration:1ms !important}}}}
:focus-visible{{outline:2px solid var(--color-focus);outline-offset:2px}}
</style>
</head>
<body><main>
<h1>Directions</h1>
<p>Three generated structural interpretations of the brief. Choose one, combine them, or ask for more.</p>
<nav aria-label="Direction prototypes">{''.join(f'<a href="{m["index"]}">{m["label"]}</a>' for m in made)}</nav>
{cards}
</main></body>
</html>
'''
    (out / 'directions.html').write_text(page, encoding='utf-8')
    print(f'design_board: wrote {len(made)} directions to {out}', file=sys.stderr)
    for m in made:
        print(f"  {m['dir']}: {m['label']} — {m['why']}", file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
