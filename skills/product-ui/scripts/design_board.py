#!/usr/bin/env python3
"""Generate three genuinely different visual directions for one brief.

Usage:
  python3 design_board.py --brief site.json --out directions/ [--kind landing|app|story]

No fixed exemplar gallery: each direction is the same brief rendered with a
different layout, density, radius personality, art composition and seed. Each
subfolder contains a runnable prototype plus tokens and checks; directions.html
and design.json record the options for the user to choose or combine.
"""
import argparse, json, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
sys.path.insert(0, str(HERE))
import tokens as tok  # noqa: E402
import art as artmod  # noqa: E402

VARIANTS = [
    {"id": "direct", "label": "Direct and clean", "why": "Left-aligned split hero, comfortable density, friendly radii, calm horizon art.", "layout": "split", "density": "comfortable", "radius": "friendly", "composition": "horizon", "seed": "11"},
    {"id": "editorial", "label": "Editorial and spacious", "why": "Text-led editorial hero, large vertical rhythm, sharp corners, field-like layered art.", "layout": "editorial", "density": "large", "radius": "sharp", "composition": "field", "seed": "29"},
    {"id": "bold", "label": "Centred and bold", "why": "Centred statement hero, pill radius, radial art and a stronger focal burst.", "layout": "centred", "density": "comfortable", "radius": "pill", "composition": "radial", "seed": "47"},
]


def main():
    ap = argparse.ArgumentParser(description="Generate three visual direction prototypes.")
    ap.add_argument("--brief", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--kind", choices=["landing", "app", "story"])
    a = ap.parse_args()
    try:
        brief = json.loads(Path(a.brief).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"design_board: cannot read brief: {e}", file=sys.stderr)
        return 2
    if not isinstance(brief, dict):
        print("design_board: brief must be a JSON object", file=sys.stderr)
        return 2
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    main_hex = brief.get("main", "#0B5D4F")
    if not tok.HEX_RE.match(str(main_hex)):
        print("design_board: main must be a hex colour", file=sys.stderr)
        return 2
    pal = tok.build_colors(str(main_hex))
    colors = pal["dark"] if brief.get("mode") == "dark" else pal["light"]
    base_pal = [colors["bg"], colors["text"], colors["action"], colors["accent"]]
    if sum(1 for c in base_pal if artmod.is_chromatic(c)) < 2:
        base_pal += ["#0B5D4F", "#D6B992"]
    made = []
    for v in VARIANTS:
        b = json.loads(json.dumps(brief))
        if a.kind:
            b["kind"] = a.kind
        b.setdefault("kind", "landing")
        for k in ("layout", "density", "radius", "seed"):
            b[k] = v[k]
        if b.get("kind") == "landing":
            b.setdefault("surface", "marketing")
        art = b.get("art") if isinstance(b.get("art"), dict) else {}
        art = dict(art)
        art.setdefault("prompt", b.get("look") or b.get("headline") or b.get("name") or "product world")
        art.setdefault("palette", base_pal)
        art.setdefault("motifs", b.get("look") or "")
        art["composition"] = v["composition"]
        art["seed"] = v["seed"]
        b["art"] = art
        d = out / f"direction-{len(made) + 1}"
        d.mkdir(parents=True, exist_ok=True)
        vf = d / "brief.json"
        vf.write_text(json.dumps(b, indent=2), encoding="utf-8")
        cmd = [sys.executable, str(HERE / "scaffold.py"), "--brief", str(vf), "--out", str(d)]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print(f"design_board: scaffold failed for {v['label']}: {res.stderr[-500:]}", file=sys.stderr)
            return 2
        made.append({**v, "dir": d.name, "index": f"{d.name}/index.html"})
    (out / "design.json").write_text(json.dumps({"brief": brief, "directions": made}, indent=2), encoding="utf-8")
    cards = "".join(f'<article><h2><a href="{m["index"]}">{m["label"]}</a></h2><p>{m["why"]}</p><p class="meta">{m["layout"]}, {m["density"]}, {m["radius"]} radius, art {m["composition"]}</p></article>' for m in made)
    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Directions — {brief.get("name", "Product UI")}</title>
<meta name="description" content="Three generated visual direction prototypes for {brief.get("name", "Product UI")}.">
<meta property="og:title" content="Directions — {brief.get("name", "Product UI")}">
<meta property="og:description" content="Three generated visual direction prototypes.">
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
<h1>Choose a direction</h1>
<p>These are three generated interpretations of your brief, not fixed templates. Pick one, combine parts, or ask for more options.</p>
<nav aria-label="Direction prototypes">{"".join(f'<a href="{m["index"]}">{m["label"]}</a>' for m in made)}</nav>
{cards}
</main></body>
</html>
'''
    (out / "directions.html").write_text(page, encoding="utf-8")
    print(f"design_board: wrote {len(made)} directions to {out}", file=sys.stderr)
    for m in made:
        print(f"  {m['dir']}: {m['label']}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
