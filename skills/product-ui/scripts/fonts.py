#!/usr/bin/env python3
"""Search and prepare high-quality fonts for a product-ui look.

Usage:
  python3 fonts.py --look "quiet editorial warm serif" [--category serif|sans|mono|display]
  python3 fonts.py --look "technical data dashboard" --pair
  python3 fonts.py --list
  python3 fonts.py --download Fraunces --out assets/fonts --weights 400,500,600

Curated open-font catalogue ranks families by the user's look words and prints
license, source, fallback stack, search links and CSS variables for tokens.py.
README: live web_search ("<look> font pairing site:fonts.google.com OR
site:fontshare.com") is still the way to check new releases and licenses;
--download fetches Google Fonts woff2 + @font-face CSS when network is allowed.
No dependencies; no network unless --download is used.
"""
import argparse, json, re, sys, urllib.parse, urllib.request
from pathlib import Path

FALLBACK = {
    "serif": "Georgia, 'Times New Roman', serif",
    "sans": "system-ui, -apple-system, 'Segoe UI', sans-serif",
    "mono": "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace",
    "display": "system-ui, -apple-system, 'Segoe UI', sans-serif",
}

# Curated high-quality / distinctive families; OFL = SIL Open Font License.
FONTS = [
    ("Fraunces", "display", "OFL-1.1", "https://fonts.google.com/specimen/Fraunces", True, "warm editorial expressive soft display variable"),
    ("Newsreader", "serif", "OFL-1.1", "https://fonts.google.com/specimen/Newsreader", True, "editorial reading warm quiet news longform"),
    ("Source Serif 4", "serif", "OFL-1.1", "https://fonts.google.com/specimen/Source+Serif+4", True, "editorial reading calm technical trustworthy"),
    ("Instrument Serif", "display", "OFL-1.1", "https://fonts.google.com/specimen/Instrument+Serif", False, "editorial elegant sharp expressive display"),
    ("Playfair Display", "display", "OFL-1.1", "https://fonts.google.com/specimen/Playfair+Display", True, "luxury editorial elegant display fashion"),
    ("DM Serif Display", "display", "OFL-1.1", "https://fonts.google.com/specimen/DM+Serif+Display", False, "editorial classic bold display"),
    ("Libre Baskerville", "serif", "OFL-1.1", "https://fonts.google.com/specimen/Libre+Baskerville", False, "reading trustworthy classic editorial"),
    ("Literata", "serif", "OFL-1.1", "https://fonts.google.com/specimen/Literata", True, "reading warm longform calm editorial"),
    ("Lora", "serif", "OFL-1.1", "https://fonts.google.com/specimen/Lora", True, "warm editorial classic friendly"),
    ("Crimson Pro", "serif", "OFL-1.1", "https://fonts.google.com/specimen/Crimson+Pro", True, "editorial bookish quiet classic"),
    ("Public Sans", "sans", "OFL-1.1", "https://fonts.google.com/specimen/Public+Sans", True, "clean neutral civic trustworthy readable"),
    ("Manrope", "sans", "OFL-1.1", "https://fonts.google.com/specimen/Manrope", True, "modern clean product ui friendly geometric"),
    ("Work Sans", "sans", "OFL-1.1", "https://fonts.google.com/specimen/Work+Sans", True, "clean practical product readable neutral"),
    ("Figtree", "sans", "OFL-1.1", "https://fonts.google.com/specimen/Figtree", True, "friendly clean product modern warm"),
    ("Plus Jakarta Sans", "sans", "OFL-1.1", "https://fonts.google.com/specimen/Plus+Jakarta+Sans", True, "modern product clean geometric warm"),
    ("Albert Sans", "sans", "OFL-1.1", "https://fonts.google.com/specimen/Albert+Sans", True, "clean quiet product modern readable"),
    ("Instrument Sans", "sans", "OFL-1.1", "https://fonts.google.com/specimen/Instrument+Sans", True, "clean precise product editorial modern"),
    ("Onest", "sans", "OFL-1.1", "https://fonts.google.com/specimen/Onest", True, "friendly clean product readable modern"),
    ("Geist", "sans", "OFL-1.1", "https://fonts.google.com/specimen/Geist", True, "technical clean product developer modern"),
    ("Archivo", "sans", "OFL-1.1", "https://fonts.google.com/specimen/Archivo", True, "technical wide expressive editorial product"),
    ("Bricolage Grotesque", "display", "OFL-1.1", "https://fonts.google.com/specimen/Bricolage+Grotesque", True, "expressive quirky editorial modern display"),
    ("Space Grotesk", "display", "OFL-1.1", "https://fonts.google.com/specimen/Space+Grotesk", True, "technical sharp expressive display product"),
    ("Sora", "display", "OFL-1.1", "https://fonts.google.com/specimen/Sora", True, "technical modern clean product display"),
    ("IBM Plex Sans", "sans", "OFL-1.1", "https://fonts.google.com/specimen/IBM+Plex+Sans", False, "technical enterprise trustworthy data"),
    ("IBM Plex Mono", "mono", "OFL-1.1", "https://fonts.google.com/specimen/IBM+Plex+Mono", False, "technical data code mono enterprise"),
    ("JetBrains Mono", "mono", "OFL-1.1", "https://fonts.google.com/specimen/JetBrains+Mono", True, "code developer technical data mono"),
    ("Space Mono", "mono", "OFL-1.1", "https://fonts.google.com/specimen/Space+Mono", False, "technical quirky data code mono"),
    ("Fira Code", "mono", "OFL-1.1", "https://fonts.google.com/specimen/Fira+Code", True, "code developer data ligatures mono"),
    ("Source Code Pro", "mono", "OFL-1.1", "https://fonts.google.com/specimen/Source+Code+Pro", True, "code technical data mono readable"),
    ("DM Mono", "mono", "OFL-1.1", "https://fonts.google.com/specimen/DM+Mono", False, "quiet technical data code mono"),
    ("Clash Display", "display", "Fontshare ITF Free Font License (verify)", "https://www.fontshare.com/fonts/clash-display", False, "bold editorial fashion expressive display"),
    ("Satoshi", "sans", "Fontshare ITF Free Font License (verify)", "https://www.fontshare.com/fonts/satoshi", True, "modern clean geometric product friendly"),
    ("General Sans", "sans", "Fontshare ITF Free Font License (verify)", "https://www.fontshare.com/fonts/general-sans", True, "clean neutral product modern trustworthy"),
    ("Switzer", "sans", "Fontshare ITF Free Font License (verify)", "https://www.fontshare.com/fonts/switzer", True, "editorial clean neutral product modern"),
    ("Cabinet Grotesk", "display", "Fontshare ITF Free Font License (verify)", "https://www.fontshare.com/fonts/cabinet-grotesk", True, "expressive modern editorial display product"),
]


def entries():
    out = []
    for fam, cat, lic, src, var, tags in FONTS:
        out.append({"family": fam, "category": cat, "license": lic, "source": src, "variable": var,
                    "tags": tags.split(), "google": fam if "fonts.google.com" in src else None})
    return out


def rank(look, category=None):
    words = [w for w in re.findall(r"[a-z0-9-]+", look.lower()) if len(w) > 2]
    scored = []
    for e in entries():
        if category and e["category"] != category:
            continue
        hay = (e["family"] + " " + " ".join(e["tags"])).lower()
        score = 0
        for w in words:
            if w in hay:
                score += 3 if w in e["tags"] else 1
        if "variable" in words and e["variable"]:
            score += 2
        if any(w in e["tags"] for w in ("editorial", "warm", "quiet")) and e["category"] in ("serif", "display"):
            score += 1
        scored.append((score, e["family"], e))
    scored.sort(key=lambda x: (-x[0], x[1]))
    # ensure broad variety when look is empty: prefer distinct categories
    seen_cats = set()
    chosen = []
    for score, fam, e in scored:
        if not words and e["category"] in seen_cats:
            continue
        chosen.append((score, e))
        seen_cats.add(e["category"])
        if len(chosen) >= 6:
            break
    return chosen


def stack(e):
    return f'"{e["family"]}", {FALLBACK[e["category"]]}'


def search_links(look):
    q = look.strip() or "editorial warm product"
    return [
        f"https://fonts.google.com/?query={urllib.parse.quote_plus(q)}",
        f"https://www.fontshare.com/search?q={urllib.parse.quote_plus(q)}",
        f"web_search: \"{q}\" font pairing site:fonts.google.com OR site:fontshare.com (verify license/current release)",
    ]


def print_list():
    for e in entries():
        print(f'{e["family"]:20} {e["category"]:7} {"var" if e["variable"] else "static":6} {e["license"]:42} {e["source"]}')


def print_recommendations(look, category, limit):
    ranked = rank(look, category)
    print(f"Look: {look or '(not given — general high-quality options)'}")
    print("Curated open-font shortlist (verify live options/licenses with web_search before shipping):")
    shown = ranked[:limit]
    for i, (_, e) in enumerate(shown, 1):
        print(f'{i}. {e["family"]} — {e["category"]} · {"variable" if e["variable"] else "static"} · {e["license"]}')
        print(f'   tags: {" ".join(e["tags"])}')
        print(f'   source: {e["source"]}')
        print(f'   stack: {stack(e)}')
    print("\nLive search:")
    for link in search_links(look):
        print(f"  {link}")
    return shown


def pick_pair(shown):
    display = next((e for _, e in shown if e["category"] in ("display", "serif")), None)
    body = next((e for _, e in shown if e["category"] == "sans"), None)
    if not display or not body:
        allr = entries()
        display = display or next(e for e in allr if e["category"] in ("display", "serif"))
        body = body or next(e for e in allr if e["category"] == "sans")
    mono = next((e for _, e in shown if e["category"] == "mono"), None) or next(e for e in entries() if e["category"] == "mono")
    return display, body, mono


def print_pair(look, category):
    shown = print_recommendations(look, category, 8)
    display, body, mono = pick_pair(shown)
    cli = lambda e: f'{e["family"]}, {FALLBACK[e["category"]]}'
    print("\nSuggested pair + tokens.py inputs:")
    print(f'--font-display "{cli(display)}"')
    print(f'--font-sans "{cli(body)}"')
    print(f'--font-mono "{cli(mono)}"')
    print('CSS variables:')
    print(f'  --font-display: {stack(display)};')
    print(f'  --font-sans: {stack(body)};')
    print(f'  --font-mono: {stack(mono)};')
    print('Record why these fit the look in DESIGN.md; avoid Inter/Roboto/geometric-trend defaults without a reason.')


def download(family, out_dir, weights):
    e = next((x for x in entries() if x["family"].lower() == family.lower()), None)
    if not e:
        print(f"fonts: unknown family {family!r}; use --list or live search", file=sys.stderr)
        return 2
    if not e["google"]:
        print(f"fonts: {family} is not downloadable via Google Fonts here; download from {e['source']} and verify its license", file=sys.stderr)
        return 2
    fam_plus = e["google"].replace(" ", "+")
    url = f"https://fonts.googleapis.com/css2?family={fam_plus}:wght@{';'.join(weights)}&display=swap"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124 Safari/537.36"})
    try:
        css = urllib.request.urlopen(req, timeout=20).read().decode("utf-8")
    except Exception as err:
        print(f"fonts: network unavailable or Google Fonts failed: {err}", file=sys.stderr)
        return 2
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    faces = []
    seen = {}
    for block in re.findall(r"@font-face\s*\{[^}]*\}", css):
        wm = re.search(r"font-weight\s*:\s*([^;]+)", block)
        um = re.search(r"url\((https://[^)]+\.woff2)\)", block)
        if not um:
            continue
        weight = (wm.group(1).strip() if wm else "400").replace(" ", "-")
        src_url = um.group(1)
        if src_url not in seen:
            fn = f"{e['family'].lower().replace(' ', '-')}-{weight}.woff2"
            try:
                data = urllib.request.urlopen(urllib.request.Request(src_url, headers=req.headers), timeout=20).read()
            except Exception as err:
                print(f"fonts: failed downloading {src_url}: {err}", file=sys.stderr)
                return 2
            (out / fn).write_bytes(data)
            seen[src_url] = fn
        faces.append(f"@font-face {{\n  font-family: '{e['family']}';\n  font-style: normal;\n  font-weight: {wm.group(1).strip() if wm else '400'};\n  font-display: swap;\n  src: url('./{seen[src_url]}') format('woff2');\n}}")
    if not faces:
        print("fonts: no woff2 faces returned; family/weights may not be variable on Google Fonts", file=sys.stderr)
        return 2
    css_path = out / "fonts.css"
    existing = css_path.read_text(encoding="utf-8") if css_path.exists() else ""
    blocks = re.findall(r"@font-face\s*\{[^}]*\}", existing)
    seen_src = set(re.findall(r"url\('([^']+)'\)", existing))
    for face in faces:
        src = re.search(r"url\('([^']+)'\)", face)
        key = src.group(1) if src else ""
        if key and key not in seen_src:
            blocks.append(face)
            seen_src.add(key)
    css_path.write_text("\n".join(blocks) + "\n", encoding="utf-8")
    info_path = out / "FONT-INFO.txt"
    info = info_path.read_text(encoding="utf-8") if info_path.exists() else ""
    entry = f"Family: {e['family']}\nLicense: {e['license']}\nSource: {e['source']}\nDownloaded via Google Fonts CSS for weights {weights}.\nVerify the license and keep the license file with the font assets.\n"
    if f"Family: {e['family']}\n" not in info:
        info = (info + "\n" + entry) if info else entry
    info_path.write_text(info, encoding="utf-8")
    print(f"fonts: wrote {len(seen)} woff2 files + fonts.css to {out} ({e['license']})", file=sys.stderr)
    print(stack(e))
    return 0


def main():
    ap = argparse.ArgumentParser(description="Search/rank open fonts and prepare CSS/self-hosted files.")
    ap.add_argument("--look", default="", help="look words: e.g. 'quiet editorial warm serif', 'technical data dashboard'")
    ap.add_argument("--category", choices=["all", "serif", "sans", "mono", "display"], default="all")
    ap.add_argument("--limit", type=int, default=3)
    ap.add_argument("--pair", action="store_true", help="suggest display + body + mono tokens.py inputs")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--download", metavar="FAMILY")
    ap.add_argument("--out", default="assets/fonts")
    ap.add_argument("--weights", default="400,500,600")
    a = ap.parse_args()
    if a.list:
        if a.json:
            print(json.dumps(entries(), indent=2))
        else:
            print_list()
        return 0
    if a.download:
        return download(a.download, a.out, [w.strip() for w in a.weights.split(",") if w.strip()])
    cat = None if a.category == "all" else a.category
    ranked = rank(a.look, cat)
    selected = ranked[:a.limit]
    if a.json:
        data = {
            "look": a.look, "search": search_links(a.look),
            "recommendations": [{**e, "stack": stack(e), "score": s} for s, e in selected],
        }
        if a.pair:
            shown = ranked[:8]
            display = next((e for _, e in shown if e["category"] in ("display", "serif")), selected[0][1] if selected else None)
            body = next((e for _, e in shown if e["category"] == "sans"), None)
            mono = next((e for _, e in shown if e["category"] == "mono"), None)
            data["pair"] = {k: stack(v) if v else "" for k, v in (("display", display), ("sans", body), ("mono", mono))}
        print(json.dumps(data, indent=2))
        return 0
    if a.pair:
        print_pair(a.look, cat)
    else:
        print_recommendations(a.look, cat, a.limit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
