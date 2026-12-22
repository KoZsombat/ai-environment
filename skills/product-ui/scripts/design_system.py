#!/usr/bin/env python3
"""product-ui design_system: compile a compact JSON spec into a static design-system.html sheet.

Usage:
  python3 scripts/design_system.py --schema                       # starter design-system.json
  python3 scripts/design_system.py design-system.json --out design-system/v1.html

The output is one readable, script-free HTML document: palette tokens for both themes with a
contrast table, font specimens and type scale, spacing and radii, component state examples,
motion and reduced-motion samples, hero and typography variants, Rules/Feels/Swaps/Avoid and
a version + changelog slot. Colours come from palette.py (no duplicated palette logic).
"""
import argparse
import html
import json
import os
import re
import sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from palette import build as palette_build, report as palette_report  # noqa: E402

HERO_FAMILIES = ["split", "product-first", "centered", "editorial", "instrument", "catalog-index"]
COMPONENTS = ["button", "input", "badge", "link", "disclosure"]
DENSITY_SIZES = {
    "compact": ([12, 14, 16, 18, 20], [28, 40, 56]),
    "comfortable": ([12, 14, 16, 20, 24], [32, 48, 64]),
    "large": ([13, 16, 18, 22, 28], [36, 54, 72]),
}
WEIGHT_NAMES = {100: "Thin", 200: "Extra light", 300: "Light", 400: "Regular", 500: "Medium", 600: "Semibold", 700: "Bold", 800: "Extra bold", 900: "Black"}
DEFAULT_SPACING = [0, 4, 8, 12, 16, 24, 32, 48]
DEFAULT_RADII = {"none": "0px", "control": "10px", "panel": "16px", "pill": "999px"}
DEFAULT_MOTION = {"fast": "150ms", "base": "220ms", "ease": "cubic-bezier(0.2, 0.7, 0.2, 1)"}
UI_FALLBACK = "system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
MONO_FALLBACK = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

TOKEN_ROLES = [
    ("bg", "page ground"), ("bg-subtle", "recessed band"), ("surface", "raised sheet"),
    ("surface-hover", "hover ground"), ("surface-active", "pressed ground"),
    ("border-subtle", "hairline divider"), ("border", "control border"), ("border-strong", "strong edge"),
    ("text", "primary ink"), ("text-muted", "secondary ink"), ("text-faint", "hint ink, 3:1"),
    ("main", "action, link, selection, focus"), ("main-hover", "primary hover"), ("main-subtle", "primary wash"),
    ("on-main", "ink on primary fill"), ("accent", "one named emphasis, not a CTA"),
    ("accent-on", "ink on accent fill"), ("accent-subtle", "accent wash"),
    ("tone-light", "light brand tone"), ("tone-dark", "dark brand tone"),
    ("success", "status only"), ("warning", "status only"), ("danger", "status only"), ("info", "status only"),
]
SECTIONS = [
    ("palette", "Palette tokens"),
    ("typography", "Typography"),
    ("shape", "Space and shape"),
    ("components", "Component states"),
    ("motion", "Motion"),
    ("variants", "Hero and type variants"),
    ("rules", "Rules, feels, swaps, avoid"),
    ("changelog", "Version and changelog"),
]


def fail(msg):
    print(f"design_system: {msg}", file=sys.stderr)
    sys.exit(2)


def esc(value):
    out = html.escape(str(value), quote=True)
    return out.replace("\u2192", "&#8594;").replace("\u2190", "&#8592;")


def size_key(n):
    return f"{n:g}".replace(".", "-")


def num(values, label):
    if isinstance(values, bool) or not isinstance(values, (int, float)):
        fail(f"{label} must be numbers, got {values!r}")
    return values


def string_list(spec, key, label=None):
    raw = spec.get(key, [])
    if raw is None:
        return []
    if not isinstance(raw, list):
        fail(f"{key} must be a list of strings")
    out = []
    for i, item in enumerate(raw):
        if isinstance(item, dict) and "text" in item:
            item = item["text"]
        if not isinstance(item, str):
            fail(f"{key}[{i}] must be a string (label: {label or key})")
        if item.strip():
            out.append(item.strip())
    return out


def normalize_radii(raw):
    if raw is None:
        items = list(DEFAULT_RADII.items())
    elif isinstance(raw, dict):
        items = list(raw.items())
    elif isinstance(raw, list):
        items = []
        for i, item in enumerate(raw):
            if isinstance(item, dict):
                if "name" not in item or "value" not in item:
                    fail(f"radii[{i}] needs name and value")
                items.append((item["name"], item["value"]))
            elif isinstance(item, str):
                items.append((f"r{i}", item))
            else:
                fail(f"radii[{i}] must be a name/value object or a CSS value string")
    else:
        fail("radii must be an object or a list")
    if not items or len(items) > 4:
        fail(f"radii allows 1 to 4 entries, got {len(items)}")
    out, seen = [], set()
    for i, (name, value) in enumerate(items):
        slug = re.sub(r"[^a-z0-9-]+", "-", str(name).lower()).strip("-") or f"r{i}"
        if slug in seen:
            fail(f"duplicate radius name: {slug}")
        seen.add(slug)
        val = str(value).strip()
        if re.fullmatch(r"\d+(?:\.\d+)?", val):
            val += "px"
        if not re.fullmatch(r"\d+(?:\.\d+)?(?:px|rem|em|%)", val):
            fail(f"invalid radius value for {slug}: {value!r}")
        out.append((slug, val))
    return out


def normalize_fonts(spec):
    raw = spec.get("fonts", spec.get("font"))
    fallback = UI_FALLBACK
    ui = mono = None
    if raw is None:
        ui = "Inter"
        mono = "JetBrains Mono"
    elif isinstance(raw, str):
        ui = raw
    elif isinstance(raw, list):
        if not raw:
            fail("fonts list cannot be empty")
        ui = raw[0]
        mono = raw[1] if len(raw) > 1 else None
    elif isinstance(raw, dict):
        ui = raw.get("ui") or raw.get("sans") or raw.get("primary") or raw.get("display")
        mono = raw.get("mono")
        if not ui:
            fail("fonts.ui is required when fonts is an object")
    else:
        fail("fonts must be a string, a list, or an object with ui/mono")
    if not isinstance(ui, str) or not ui.strip():
        fail("fonts.ui must be a non-empty string")

    def family(name, base_fallback):
        name = str(name).strip()
        if any(c in name for c in ";{}<>\\\n\r"):
            fail(f"unsafe character in font name: {name!r}")
        if "," in name or "'" in name or '"' in name:
            if ";" in name or "{" in name or "}" in name:
                fail(f"unsafe character in font name: {name!r}")
            return name.replace('"', "'")
        return f"'{name}', {base_fallback}"

    ui_css = family(ui, fallback)
    mono_name = mono.strip() if isinstance(mono, str) and mono.strip() else None
    mono_css = family(mono_name, MONO_FALLBACK) if mono_name else MONO_FALLBACK
    return {"ui_name": ui.strip(), "mono_name": mono_name, "ui_css": ui_css, "mono_css": mono_css, "mono_fallback": not mono_name}


def normalize_spec(spec):
    if not isinstance(spec, dict):
        fail("spec must be a JSON object")
    brand = str(spec.get("brand") or "").strip()
    if not brand:
        fail("brand is required")
    main = str(spec.get("main") or "").strip()
    if not re.fullmatch(r"#?(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})", main):
        fail(f"main must be a hex colour like #CC3333, got {main!r}")
    if not main.startswith("#"):
        main = "#" + main
    main = main.upper()
    mode = str(spec.get("mode") or "light").lower()
    if mode not in {"light", "dark", "system"}:
        fail("mode must be light, dark or system")
    density = str(spec.get("density") or "comfortable").lower()
    if density not in DENSITY_SIZES:
        fail("density must be compact, comfortable or large")
    status = str(spec.get("status") or "draft").lower()
    if status not in {"draft", "locked"}:
        fail("status must be draft or locked")
    version = str(spec.get("version") or "v1").strip() or "v1"
    lang = str(spec.get("lang") or "en").strip() or "en"
    if not re.fullmatch(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*", lang):
        fail(f"invalid lang tag: {lang!r}")
    default_ui, default_display = DENSITY_SIZES[density]

    def size_list(key, default, limit, minimum=12):
        raw = spec.get(key, default)
        if raw is None:
            raw = default
        if not isinstance(raw, list) or not raw or len(raw) > limit:
            fail(f"{key} must be a list of 1 to {limit} numbers")
        vals = sorted({num(v, f"{key}[]") for v in raw})
        for v in vals:
            if v < minimum:
                fail(f"{key} contains {v}px; text below {minimum}px is not allowed")
            if v > 160:
                fail(f"{key} contains {v}px; keep sizes at or below 160px")
        return vals

    ui_sizes = size_list("uiSizes", default_ui, 5)
    display_sizes = size_list("displaySizes", default_display, 3)
    raw_weights = spec.get("weights", [400, 500, 600])
    if not isinstance(raw_weights, list) or not raw_weights or len(raw_weights) > 3:
        fail("weights must be a list of 1 to 3 numbers")
    weights = sorted({int(num(w, "weights[]")) for w in raw_weights})
    for w in weights:
        if w not in WEIGHT_NAMES:
            fail(f"weight {w} is not a standard 100-900 weight")
    raw_spacing = spec.get("spacing", DEFAULT_SPACING)
    if not isinstance(raw_spacing, list) or not raw_spacing:
        fail("spacing must be a non-empty list of px numbers")
    spacing = sorted({num(v, "spacing[]") for v in raw_spacing})
    for v in spacing:
        if v < 0 or v > 512:
            fail(f"spacing value {v} must be between 0 and 512")
    radii = normalize_radii(spec.get("radii"))
    fonts = normalize_fonts(spec)

    raw_components = spec.get("components", COMPONENTS)
    if raw_components is None:
        raw_components = COMPONENTS
    if not isinstance(raw_components, list):
        fail("components must be a list")
    components = []
    for i, c in enumerate(raw_components):
        if not isinstance(c, str) or c not in COMPONENTS:
            fail(f"components[{i}] must be one of: {', '.join(COMPONENTS)}")
        if c not in components:
            components.append(c)

    motion_raw = spec.get("motion", {})
    if motion_raw is None:
        motion_raw = {}
    if not isinstance(motion_raw, dict):
        fail("motion must be an object")
    motion = dict(DEFAULT_MOTION)
    for k in ("fast", "base"):
        v = motion_raw.get(k, motion[k])
        if not isinstance(v, str) or not re.fullmatch(r"\d+(?:\.\d+)?m?s", v.strip()):
            fail(f"motion.{k} must be a duration like 150ms or 0.2s")
        motion[k] = v.strip()
    ease = str(motion_raw.get("ease", motion["ease"])).strip()
    if any(ch in ease for ch in ";{}<>"):
        fail("motion.ease contains unsafe characters")
    motion["ease"] = ease

    copy_raw = spec.get("copy", {})
    if copy_raw is None:
        copy_raw = {}
    if not isinstance(copy_raw, dict):
        fail("copy must be an object")
    copy = {
        "summary": str(copy_raw.get("summary") or "Static design-system sheet: tokens, type, spacing, components, motion and rules, versioned with the site."),
        "headline": str(copy_raw.get("headline") or "Build from the system, not the template."),
        "sample": str(copy_raw.get("sample") or "Body copy set at the base size, with a measure that stays readable."),
        "mono": str(copy_raw.get("mono") or "token --main"),
    }
    for k, v in copy.items():
        if not v.strip():
            fail(f"copy.{k} cannot be empty")

    # hero variants
    raw_heroes = spec.get("heroVariants", [])
    if raw_heroes is None:
        raw_heroes = []
    if not isinstance(raw_heroes, list):
        fail("heroVariants must be a list")
    heroes, hero_ids = [], set()
    for i, item in enumerate(raw_heroes):
        if not isinstance(item, dict):
            fail(f"heroVariants[{i}] must be an object with id, family, headline, note")
        hid = str(item.get("id") or chr(65 + i)).strip()
        if hid in hero_ids:
            fail(f"duplicate hero variant id: {hid}")
        hero_ids.add(hid)
        family = str(item.get("family") or "editorial").strip()
        if family not in HERO_FAMILIES:
            fail(f"heroVariants[{i}].family must be one of: {', '.join(HERO_FAMILIES)}")
        heroes.append({
            "id": hid,
            "family": family,
            "headline": str(item.get("headline") or copy["headline"]),
            "note": str(item.get("note") or ""),
        })
    chosen_hero = spec.get("chosenHero")
    if chosen_hero is not None:
        chosen_hero = str(chosen_hero).strip()
        if heroes and chosen_hero not in hero_ids:
            fail(f"chosenHero {chosen_hero!r} does not match any heroVariants id")
        if not heroes:
            chosen_hero = None
    elif heroes:
        chosen_hero = None

    # typography variants
    raw_types = spec.get("typeVariants", [])
    if raw_types is None:
        raw_types = []
    if not isinstance(raw_types, list):
        fail("typeVariants must be a list")
    types, type_ids = [], set()
    for i, item in enumerate(raw_types):
        if not isinstance(item, dict):
            fail(f"typeVariants[{i}] must be an object")
        tid = str(item.get("id") or chr(65 + i)).strip()
        if tid in type_ids:
            fail(f"duplicate type variant id: {tid}")
        type_ids.add(tid)
        font_key = str(item.get("font") or "ui").lower()
        if font_key in {"sans", "display", "body"}:
            font_key = "ui"
        if font_key not in {"ui", "mono"}:
            fail(f"typeVariants[{i}].font must be ui or mono")
        size = item.get("size")
        if size is None:
            size = display_sizes[0] if display_sizes else ui_sizes[-1]
        size = num(size, f"typeVariants[{i}].size")
        if size < 12 or size > 160:
            fail(f"typeVariants[{i}].size must be between 12 and 160")
        weight = item.get("weight")
        if weight is None:
            weight = weights[max(0, min(1, len(weights) - 1))] if font_key == "ui" else weights[0]
        weight = int(num(weight, f"typeVariants[{i}].weight"))
        if weight not in weights:
            fail(f"typeVariants[{i}].weight {weight} must be one of weights: {weights}")
        types.append({
            "id": tid, "label": str(item.get("label") or f"Variant {tid}"),
            "sample": str(item.get("sample") or copy["headline"]), "font": font_key,
            "size": size, "weight": weight, "note": str(item.get("note") or ""),
        })
    chosen_type = spec.get("chosenType")
    if chosen_type is not None:
        chosen_type = str(chosen_type).strip()
        if types and chosen_type not in type_ids:
            fail(f"chosenType {chosen_type!r} does not match any typeVariants id")
        if not types:
            chosen_type = None

    # swaps
    raw_swaps = spec.get("swaps", [])
    if raw_swaps is None:
        raw_swaps = []
    if not isinstance(raw_swaps, list):
        fail("swaps must be a list")
    swaps = []
    for i, item in enumerate(raw_swaps):
        if isinstance(item, str):
            if item.strip():
                swaps.append({"kind": "text", "text": item.strip()})
        elif isinstance(item, dict):
            a, b = item.get("from"), item.get("to")
            if a and b:
                swaps.append({"kind": "pair", "from": str(a), "to": str(b)})
            elif "text" in item:
                swaps.append({"kind": "text", "text": str(item["text"])})
            else:
                fail(f"swaps[{i}] needs from and to, or text")
        else:
            fail(f"swaps[{i}] must be a string or an object")

    raw_log = spec.get("changelog", [])
    if raw_log is None:
        raw_log = []
    if not isinstance(raw_log, list):
        fail("changelog must be a list")
    changelog = []
    for i, item in enumerate(raw_log):
        if not isinstance(item, dict):
            fail(f"changelog[{i}] must be an object")
        fb = item.get("feedback", [])
        if isinstance(fb, str):
            fb = [fb]
        if not isinstance(fb, list):
            fail(f"changelog[{i}].feedback must be a list of strings")
        changelog.append({
            "version": str(item.get("version") or version),
            "date": str(item.get("date") or ""),
            "note": str(item.get("note") or item.get("change") or ""),
            "feedback": [str(x) for x in fb if str(x).strip()],
        })
    if not changelog:
        changelog = [{"version": version, "date": "", "note": "Initial design-system sheet from palette.py tokens.", "feedback": []}]

    glyph_raw = str(spec.get("glyph") or "").strip()
    if not glyph_raw:
        glyph_raw = (re.sub(r"[^0-9A-Za-z]", "", brand) or "D")[:1].upper()
    glyph = glyph_raw[:2]

    signature = str(spec.get("signature") or "").strip()

    # semantic radius aliases
    rmap = dict(radii)
    control = rmap.get("control") or rmap.get("button") or rmap.get("input") or (radii[1][1] if len(radii) > 1 else radii[0][1])
    block = rmap.get("panel") or rmap.get("card") or rmap.get("block") or (radii[-1][1])
    if block == "999px" and len(radii) > 1:
        block = radii[-2][1]
    pill = rmap.get("pill") or block

    all_sizes = sorted(set(ui_sizes + display_sizes + [t["size"] for t in types] + [12]))
    all_weights = sorted(set(weights) | (set() if not types else {t["weight"] for t in types}))

    return {
        "brand": brand, "main": main, "mode": mode, "density": density, "status": status, "version": version,
        "lang": lang, "ui_sizes": ui_sizes, "display_sizes": display_sizes, "weights": weights,
        "spacing": spacing, "radii": radii, "radii_control": control, "radii_block": block, "radii_pill": pill,
        "fonts": fonts, "components": components, "motion": motion, "copy": copy,
        "heroes": heroes, "chosen_hero": chosen_hero, "types": types, "chosen_type": chosen_type,
        "rules": string_list(spec, "rules"), "feels": string_list(spec, "feels"), "avoid": string_list(spec, "avoid"),
        "swaps": swaps, "changelog": changelog, "glyph": glyph, "signature": signature,
        "all_sizes": all_sizes, "all_weights": all_weights,
    }


def starter_schema():
    ui, display = DENSITY_SIZES["comfortable"]
    return {
        "brand": "Brand",
        "version": "v1",
        "status": "draft",
        "lang": "en",
        "main": "#0A5CFF",
        "mode": "light",
        "density": "comfortable",
        "fonts": {"ui": "Inter", "mono": "JetBrains Mono"},
        "uiSizes": ui,
        "displaySizes": display,
        "weights": [400, 500, 600],
        "spacing": DEFAULT_SPACING,
        "radii": DEFAULT_RADII,
        "components": COMPONENTS,
        "motion": DEFAULT_MOTION,
        "copy": {
            "summary": "One static sheet for the tokens, type, states, motion and rules this site is built from.",
            "headline": "Build from the system, not the template.",
            "sample": "Body copy set at the base size, with a measure that stays readable.",
            "mono": "token --main",
        },
        "signature": "",
        "heroVariants": [
            {"id": "A", "family": "split", "headline": "Copy beside the product", "note": "Two columns: argument left, product right."},
            {"id": "B", "family": "editorial", "headline": "Type-led spread", "note": "Asymmetric type with one proof object at scale."},
        ],
        "chosenHero": "A",
        "typeVariants": [
            {"id": "A", "label": "UI face for display", "sample": "One idea at display size.", "font": "ui", "weight": 600},
            {"id": "B", "label": "Mono for technical labels", "sample": "token --main 24px", "font": "mono", "weight": 400},
        ],
        "chosenType": "A",
        "rules": [
            "Components use tokens only; no raw colour values outside the token block.",
            "Main carries primary action, links, selection and focus; accent marks one named emphasis and never a second action.",
            "At most four radii, three weights, five UI sizes and three display sizes.",
        ],
        "feels": ["calm", "precise", "technical"],
        "swaps": [
            {"from": "Soft drop shadow", "to": "One hairline border"},
            {"from": "Decorative gradient", "to": "One flat surface step"},
        ],
        "avoid": ["Invented statistics and fake logos", "Motion without a state change", "Repeated three-card grids"],
        "changelog": [
            {"version": "v1", "date": "", "note": "Initial sheet generated from palette.py tokens.", "feedback": []},
        ],
    }

BASE_CSS = r"""
* { box-sizing: border-box; }
html { color-scheme: light dark; -webkit-text-size-adjust: 100%; }
html[data-theme="light"] { color-scheme: light; }
html[data-theme="dark"] { color-scheme: dark; }
body { margin: 0; background: var(--bg); color: var(--text); font-family: var(--font-ui); font-size: var(--t-__BASE__); line-height: 1.5; overflow-wrap: break-word; -webkit-font-smoothing: antialiased; }
h1, h2, h3, p, ul, ol { margin: 0; }
a { color: var(--main); }
code { font-family: var(--font-mono); font-size: inherit; }
.wrap { width: 100%; max-width: 1180px; margin: 0 auto; padding-left: 32px; padding-right: 32px; }
.skip { position: absolute; left: 12px; top: -80px; z-index: 10; display: inline-flex; align-items: center; min-height: 44px; padding: 0 14px; background: var(--main); color: var(--on-main); border-radius: var(--radius-ui); text-decoration: none; font-size: var(--t-14); }
.skip:focus { top: 12px; outline: 2px solid var(--text); outline-offset: 2px; }
a:focus-visible, button:focus-visible, input:focus-visible, summary:focus-visible { outline: 2px solid var(--main); outline-offset: 2px; }

.topbar { border-bottom: 1px solid var(--border); background: var(--bg-subtle); }
.topbar-inner { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 12px; min-height: 56px; padding-top: 8px; padding-bottom: 8px; }
.brand-mark { display: inline-flex; align-items: center; justify-content: center; width: 24px; height: 24px; border-radius: var(--radius-ui); background: var(--main); color: var(--on-main); font-size: var(--t-12); font-weight: var(--weight-strong); flex: none; }
.brand-name { font-size: var(--t-14); font-weight: var(--weight-strong); margin-right: auto; min-width: 0; overflow-wrap: anywhere; }
.top-meta { display: flex; flex-wrap: wrap; gap: 6px; }
.chip { display: inline-flex; align-items: center; min-height: 26px; padding: 0 9px; border: 1px solid var(--border); border-radius: var(--radius-pill); font-family: var(--font-mono); font-size: var(--t-12); line-height: 1.2; color: var(--text-muted); background: var(--bg); }
.chip-main { background: var(--main); border-color: var(--main); color: var(--on-main); }

.intro { padding-top: 40px; padding-bottom: 20px; }
.page-title { letter-spacing: -0.025em; line-height: 1.08; font-weight: var(--weight-strong); overflow-wrap: anywhere; }
.lead { margin-top: 14px; max-width: 66ch; color: var(--text-muted); font-size: var(--t-__LEAD__); line-height: 1.5; }
.signature { margin-top: 18px; padding-left: 12px; border-left: 2px solid var(--accent); max-width: 72ch; font-size: var(--t-14); }
.sig-label { display: block; font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); margin-bottom: 2px; }
.toc-wrap { padding-bottom: 8px; }
.toc { display: flex; flex-wrap: wrap; gap: 2px 6px; list-style: none; padding: 8px 0; margin: 0; border-top: 1px solid var(--border-subtle); border-bottom: 1px solid var(--border-subtle); }
.toc a { display: inline-flex; align-items: center; min-height: 44px; padding: 0 10px; color: var(--text-muted); text-decoration: none; font-size: var(--t-14); border-radius: var(--radius-ui); }
.toc a:hover { color: var(--text); background: var(--surface-hover); }

.sec { padding: 26px 0 34px; border-top: 1px solid var(--border); }
.sec-head { display: flex; align-items: baseline; gap: 12px; margin-bottom: 10px; }
.sec-num { font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); }
.sec-title { font-size: var(--t-__H2__); font-weight: var(--weight-strong); letter-spacing: -0.015em; line-height: 1.2; }
.sec-note { max-width: 76ch; color: var(--text-muted); font-size: var(--t-14); margin-bottom: 16px; }
.sub-head { font-size: var(--t-__H3__); font-weight: var(--weight-medium); margin: 24px 0 4px; letter-spacing: -0.005em; }
.sub-note { color: var(--text-muted); font-size: var(--t-14); margin-bottom: 12px; max-width: 76ch; }

.palette-pair { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.theme-panel { background: var(--bg); color: var(--text); border: 1px solid var(--border); border-radius: var(--radius-block); padding: 16px; min-width: 0; }
.panel-head { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 4px 10px; align-items: baseline; margin-bottom: 12px; }
.panel-name { font-size: var(--t-14); font-weight: var(--weight-medium); }
.panel-meta { font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); }
.swatch-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 9px 12px; list-style: none; padding: 0; margin: 0; }
.swatch-item { display: flex; align-items: center; gap: 8px; min-width: 0; }
.swatch { width: 28px; height: 28px; flex: none; border: 1px solid var(--border-strong); border-radius: var(--radius-ui); }
.swatch-text { display: flex; flex-direction: column; min-width: 0; gap: 1px; }
.swatch-text code { font-size: var(--t-12); color: var(--text); overflow-wrap: anywhere; }
.swatch-use { font-size: var(--t-12); color: var(--text-muted); line-height: 1.25; }
.contrast-wrap { margin-top: 20px; }
.contrast-summary { font-size: var(--t-14); color: var(--text-muted); margin-bottom: 8px; }
.contrast-summary .low { color: var(--danger); font-weight: var(--weight-medium); }
.contrast-list { list-style: none; padding: 0; margin: 0; border-top: 1px solid var(--border-subtle); }
.contrast-row { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 2px 16px; padding: 7px 0; border-bottom: 1px solid var(--border-subtle); font-size: var(--t-14); }
.contrast-pair { display: inline-flex; flex-wrap: wrap; align-items: baseline; gap: 4px 8px; color: var(--text); }
.contrast-need { font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); }
.contrast-vals { display: inline-flex; flex-wrap: wrap; gap: 4px 12px; }
.ratio { font-size: var(--t-12); font-family: var(--font-mono); color: var(--text-muted); }
.ratio b { color: var(--text); font-weight: var(--weight-medium); }
.ratio.is-low, .ratio.is-low b { color: var(--danger); }

.font-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.font-card { border: 1px solid var(--border); border-radius: var(--radius-block); background: var(--surface); padding: 16px; min-width: 0; }
.font-top { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 10px; margin-bottom: 8px; }
.font-tag { font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); }
.font-name { font-size: var(--t-14); font-weight: var(--weight-medium); }
.font-glyph { line-height: 1.1; overflow-wrap: anywhere; margin-bottom: 10px; }
.font-sample { color: var(--text-muted); margin-bottom: 12px; overflow-wrap: anywhere; }
.weight-list { display: flex; flex-wrap: wrap; gap: 8px 18px; list-style: none; padding: 0; margin: 0; }
.weight-item { display: inline-flex; align-items: baseline; gap: 6px; }
.weight-label { font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); }
.weight-glyph { font-size: var(--t-__WEIGHT__); line-height: 1; }
.type-list { list-style: none; padding: 0; margin: 8px 0 0; }
.type-row { display: grid; grid-template-columns: 140px minmax(0, 1fr); gap: 14px; align-items: baseline; padding: 9px 0; border-bottom: 1px solid var(--border-subtle); }
.type-label { font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); }
.type-spec { line-height: 1.3; overflow-wrap: anywhere; }

.space-list { list-style: none; padding: 0; margin: 8px 0 0; }
.space-row { display: grid; grid-template-columns: 120px minmax(0, 1fr); gap: 12px; align-items: center; padding: 5px 0; }
.space-label { font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); white-space: nowrap; }
.space-track { min-width: 0; display: flex; align-items: center; }
.space-bar { display: block; height: 10px; max-width: 100%; background: var(--main); border-radius: var(--radius-ui); }
.radius-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; list-style: none; padding: 0; margin: 8px 0 0; }
.radius-item { min-width: 0; }
.radius-tile { height: 56px; background: var(--surface); border: 1px solid var(--border-strong); margin-bottom: 6px; }
.radius-label { font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); display: block; }

.state-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; list-style: none; padding: 0; margin: 12px 0 0; }
.state { border: 1px solid var(--border); border-radius: var(--radius-block); background: var(--surface); padding: 12px; display: flex; flex-direction: column; gap: 10px; min-width: 0; }
.state-sample { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; min-height: 44px; min-width: 0; }
.state-label { font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); margin-top: auto; }
.btn { display: inline-flex; align-items: center; justify-content: center; gap: 8px; min-height: 44px; padding: 0 16px; border: 1px solid var(--main); border-radius: var(--radius-ui); background: var(--main); color: var(--on-main); font-family: var(--font-ui); font-size: var(--t-14); font-weight: var(--weight-medium); line-height: 1.2; cursor: pointer; transition: background-color var(--motion-fast) var(--ease), border-color var(--motion-fast) var(--ease), color var(--motion-fast) var(--ease); }
.btn:hover, .btn.is-hover { background: var(--main-hover); border-color: var(--main-hover); }
.btn:active, .btn.is-press { background: var(--main-hover); border-color: var(--text); }
.btn.is-focus { outline: 2px solid var(--main); outline-offset: 2px; }
.btn[aria-busy="true"] { background: var(--bg-subtle); border-color: var(--border-strong); color: var(--text); }
.btn:disabled, .btn:disabled:hover { background: var(--bg-subtle); border-color: var(--border); color: var(--text-muted); cursor: not-allowed; }
.field { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
.field-label { font-size: var(--t-12); color: var(--text-muted); }
.field-input { width: 100%; min-height: 44px; padding: 10px 12px; font-family: var(--font-ui); font-size: var(--t-14); color: var(--text); background: var(--bg); border: 1px solid var(--text-faint); border-radius: var(--radius-ui); }
.field-input.is-focus { outline: 2px solid var(--main); outline-offset: 2px; border-color: var(--main); }
.field-input[aria-invalid="true"] { border-color: var(--danger); }
.field-input:disabled { background: var(--bg-subtle); color: var(--text-muted); }
.field-msg { font-size: var(--t-12); margin: 0; line-height: 1.35; }
.field-msg.is-error { color: var(--danger); }
.field-msg.is-ok { color: var(--success); }
.badge-row { display: flex; flex-wrap: wrap; gap: 8px; }
.badge { display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border: 1px solid var(--border); border-radius: var(--radius-pill); background: var(--surface); font-size: var(--t-12); font-weight: var(--weight-medium); color: var(--text); }
.badge-dot { width: 8px; height: 8px; flex: none; border-radius: var(--radius-pill); background: var(--text-muted); }
.badge-dot.is-success { background: var(--success); }
.badge-dot.is-warning { background: var(--warning); }
.badge-dot.is-danger { background: var(--danger); }
.badge-dot.is-info { background: var(--info); }
.link { display: inline-flex; align-items: center; min-height: 44px; color: var(--main); text-decoration: underline; text-underline-offset: 2px; font-size: var(--t-14); }
.link:hover, .link.is-hover { color: var(--main-hover); text-decoration-thickness: 2px; }
.link.is-focus { outline: 2px solid var(--main); outline-offset: 2px; border-radius: var(--radius-ui); }
.disclosure { border: 1px solid var(--border); border-radius: var(--radius-block); background: var(--surface); }
.disclosure summary { display: flex; align-items: center; min-height: 44px; padding: 0 14px; font-size: var(--t-14); font-weight: var(--weight-medium); cursor: pointer; }
.disclosure p { padding: 0 14px 14px; color: var(--text-muted); font-size: var(--t-14); max-width: 76ch; }

.token-row { display: flex; flex-wrap: wrap; gap: 8px 10px; list-style: none; padding: 0; margin: 10px 0 16px; }
.token-pill { display: inline-flex; flex-wrap: wrap; align-items: baseline; gap: 6px; border: 1px solid var(--border); border-radius: var(--radius-block); background: var(--surface); padding: 7px 10px; font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); }
.token-pill b { color: var(--text); font-weight: var(--weight-medium); }
.motion-track { display: flex; align-items: center; width: 100%; max-width: 360px; height: 56px; padding: 0 6px; border: 1px solid var(--border-strong); border-radius: var(--radius-block); background: var(--bg-subtle); cursor: default; }
.motion-chip { width: 44px; height: 44px; flex: none; border-radius: var(--radius-ui); background: var(--accent); transition: transform var(--motion-base) var(--ease); }
.motion-track:hover .motion-chip, .motion-track:focus-visible .motion-chip { transform: translateX(160px); }
.motion-note { margin-top: 10px; color: var(--text-muted); font-size: var(--t-14); max-width: 72ch; }

.variant-list { list-style: none; padding: 0; margin: 12px 0 0; display: grid; gap: 10px; }
.variant { border: 1px solid var(--border); border-radius: var(--radius-block); background: var(--surface); padding: 14px 16px; min-width: 0; }
.variant.is-chosen { border-color: var(--accent); }
.variant-head { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 8px; margin-bottom: 8px; }
.variant-id { font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); }
.variant-family { font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); border: 1px solid var(--border); border-radius: var(--radius-pill); padding: 2px 8px; }
.variant-tag { font-family: var(--font-mono); font-size: var(--t-12); border-radius: var(--radius-pill); padding: 2px 8px; background: var(--accent); color: var(--accent-on); }
.variant-headline { font-weight: var(--weight-strong); line-height: 1.12; letter-spacing: -0.015em; overflow-wrap: anywhere; margin-bottom: 6px; }
.tv-sample { line-height: 1.15; overflow-wrap: anywhere; margin-bottom: 6px; }
.variant-note { color: var(--text-muted); font-size: var(--t-14); max-width: 76ch; }

.card { border: 1px solid var(--border); border-radius: var(--radius-block); background: var(--surface); padding: 16px; min-width: 0; }
.card-title { font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); font-weight: var(--weight-medium); margin-bottom: 8px; }
.rules-card { margin-bottom: 12px; }
.rule-list { padding-left: 20px; display: flex; flex-direction: column; gap: 6px; font-size: var(--t-14); }
.tri-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.item-list { padding-left: 18px; display: flex; flex-direction: column; gap: 6px; font-size: var(--t-14); }
.swap-arrow { color: var(--text-muted); font-family: var(--font-mono); font-size: var(--t-12); }
.empty-note { color: var(--text-muted); font-size: var(--t-14); }
.slot { margin-top: 12px; padding: 12px 14px; border: 1px dashed var(--border-strong); border-radius: var(--radius-block); color: var(--text-muted); font-size: var(--t-14); max-width: 84ch; }

.log-list { list-style: none; padding: 0; margin: 10px 0 0; }
.log-row { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 12px; padding: 10px 0; border-bottom: 1px solid var(--border-subtle); font-size: var(--t-14); }
.version-chip { font-family: var(--font-mono); font-size: var(--t-12); font-weight: var(--weight-medium); background: var(--main); color: var(--on-main); border-radius: var(--radius-ui); padding: 2px 7px; }
.log-date, .log-fb { font-family: var(--font-mono); font-size: var(--t-12); color: var(--text-muted); }
.log-note { flex: 1 1 100%; color: var(--text); max-width: 84ch; }

.sheet-foot { border-top: 1px solid var(--border); padding: 22px 0 44px; }
.foot-inner { display: flex; flex-wrap: wrap; gap: 4px 18px; justify-content: space-between; font-size: var(--t-12); color: var(--text-muted); }
.foot-inner code { color: var(--text); }

@media (max-width: 900px) {
  .palette-pair, .font-grid { grid-template-columns: 1fr; }
  .tri-grid { grid-template-columns: 1fr; }
}
@media (max-width: 720px) {
  .wrap { padding-left: 20px; padding-right: 20px; }
  .intro { padding-top: 28px; }
  .type-row { grid-template-columns: 1fr; gap: 2px; }
  .radius-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .space-row { grid-template-columns: 100px minmax(0, 1fr); }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { transition-duration: 0.01ms; animation-duration: 0.01ms; animation-iteration-count: 1; }
  .motion-track:hover .motion-chip, .motion-track:focus-visible .motion-chip { transform: none; }
}
"""


def token_css(pal):
    def block(theme, indent="  "):
        return "\n".join(f"{indent}--{k}: {v};" for k, v in theme.items())
    light = block(pal["light"])
    dark = block(pal["dark"])
    dark_ind = block(pal["dark"], "    ")
    return (
        f":root {{\n{light}\n}}\n\n"
        f'[data-theme="light"] {{\n{light}\n}}\n\n'
        f"@media (prefers-color-scheme: dark) {{\n  :root:not([data-theme=\"light\"]) {{\n{dark_ind}\n  }}\n}}\n\n"
        f'[data-theme="dark"] {{\n{dark}\n}}\n'
    )


def custom_css(spec):
    ui, disp, weights = spec["ui_sizes"], spec["display_sizes"], spec["weights"]
    base_size = 16 if 16 in ui else ui[min(2, len(ui) - 1)]
    lead_size = ui[-2] if len(ui) > 1 else ui[-1]
    h2_size = ui[-1]
    h3_size = ui[-2] if len(ui) > 1 else ui[-1]
    weight_glyph_size = ui[min(2, len(ui) - 1)]
    lines = [
        "  --font-ui: " + spec["fonts"]["ui_css"] + ";",
        "  --font-mono: " + spec["fonts"]["mono_css"] + ";",
    ]
    for slug, val in spec["radii"]:
        lines.append(f"  --radius-{slug}: {val};")
    lines += [
        f"  --radius-ui: {spec['radii_control']};",
        f"  --radius-block: {spec['radii_block']};",
        f"  --radius-pill: {spec['radii_pill']};",
    ]
    lines += [
        f"  --weight-regular: {weights[0]};",
        f"  --weight-medium: {weights[1] if len(weights) > 1 else weights[0]};",
        f"  --weight-strong: {weights[-1]};",
    ]
    for w in spec["all_weights"]:
        lines.append(f"  --w-{w}: {w};")
    for s in spec["all_sizes"]:
        lines.append(f"  --t-{size_key(s)}: {s:g}px;")
    lines += [
        f"  --motion-fast: {spec['motion']['fast']};",
        f"  --motion-base: {spec['motion']['base']};",
        f"  --ease: {spec['motion']['ease']};",
    ]
    root = ":root {\n" + "\n".join(lines) + "\n}\n"
    dyn = [
        ".font-ui { font-family: var(--font-ui); }",
        ".font-mono { font-family: var(--font-mono); }",
        ".field { width: 100%; }",
        ".font-note { color: var(--text-muted); font-size: var(--t-12); margin-bottom: 10px; }",
        ".state-sample .field { flex: 1 1 100%; }",
    ]
    for s in spec["all_sizes"]:
        dyn.append(f".fs-{size_key(s)} {{ font-size: var(--t-{size_key(s)}); }}")
    for w in spec["all_weights"]:
        dyn.append(f".fw-{w} {{ font-weight: var(--w-{w}); }}")
    for slug, _ in spec["radii"]:
        dyn.append(f".r-{slug} {{ border-radius: var(--radius-{slug}); }}")
    title_size = disp[len(disp) - 2] if len(disp) >= 2 else (disp[0] if disp else ui[-1])
    title_mobile = disp[0] if disp else ui[-1]
    dyn.append(f".page-title {{ font-size: var(--t-{size_key(title_size)}); }}")
    dyn.append(f"@media (max-width: 640px) {{ .page-title {{ font-size: var(--t-{size_key(title_mobile)}); }} }}")
    base = (BASE_CSS
            .replace("__BASE__", size_key(base_size))
            .replace("__LEAD__", size_key(lead_size))
            .replace("__H2__", size_key(h2_size))
            .replace("__H3__", size_key(h3_size))
            .replace("__WEIGHT__", size_key(weight_glyph_size)))
    return root + "\n" + "\n".join(dyn) + "\n" + base


def favicon_href(spec, pal):
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'>"
        f"<rect width='32' height='32' rx='7' fill='{spec['main']}'/>"
        f"<text x='16' y='22' font-family='system-ui,sans-serif' font-size='18' font-weight='700' "
        f"text-anchor='middle' fill='{pal['light']['on-main']}'>{esc(spec['glyph'])}</text>"
        "</svg>"
    )
    return "data:image/svg+xml," + quote(svg, safe="")


def size_class(spec, s):
    return f"fs-{size_key(s)}"


def section_header(num, title):
    return f'<header class="sec-head"><span class="sec-num">{num:02d}</span><h2 class="sec-title">{esc(title)}</h2></header>'


def render_palette(spec, pal):
    out = ['<p class="sec-note">Two matched themes from one main colour through palette.py: the golden-angle accent, contrast-tuned roles and fixed status hues. Swatches are token references; components never use raw values.</p>']
    out.append('<div class="palette-pair">')
    for theme, label, meta in (("light", "Light tokens", ":root"), ("dark", "Dark tokens", '[data-theme="dark"]')):
        t = pal[theme]
        items = []
        for key, use in TOKEN_ROLES:
            if key not in t:
                continue
            items.append(
                f'<li class="swatch-item"><span class="swatch" style="background: var(--{key})" aria-hidden="true"></span>'
                f'<span class="swatch-text"><code>--{key}</code><span class="swatch-use">{esc(use)}</span></span></li>'
            )
        out.append(
            f'<div class="theme-panel" data-theme="{theme}">'
            f'<div class="panel-head"><span class="panel-name">{esc(label)}</span><span class="panel-meta">{esc(meta)}</span></div>'
            f'<ul class="swatch-grid">{"".join(items)}</ul></div>'
        )
    out.append("</div>")

    rows = palette_report(pal)
    groups, idx = [], {}
    for theme, name, ratio, need, status in rows:
        key = (name, float(need))
        if key not in idx:
            idx[key] = len(groups)
            groups.append({"name": name, "need": need, "themes": {}})
        groups[idx[key]]["themes"][theme] = (ratio, status)
    lows = sum(1 for r in rows if r[4] == "LOW")
    total = len(rows)
    if lows:
        summary = f'<span class="low">{lows} of {total} pairs below target.</span>'
    else:
        summary = f"All {total} contrast pairs meet their target across light and dark."
    out.append(
        '<div class="contrast-wrap"><h3 class="sub-head">Contrast check</h3>'
        f'<p class="contrast-summary">{summary} Targets are printed beside each pair.</p>'
        '<ul class="contrast-list">'
    )
    for g in groups:
        vals = []
        for theme in ("light", "dark"):
            ratio, status = g["themes"][theme]
            cls = "ratio is-low" if status == "LOW" else "ratio"
            vals.append(f'<span class="{cls}">{theme} <b>{ratio:.2f}:1</b> {status.lower()}</span>')
        out.append(
            f'<li class="contrast-row"><span class="contrast-pair">{esc(g["name"])}'
            f'<span class="contrast-need">min {g["need"]:g}:1</span></span>'
            f'<span class="contrast-vals">{"".join(vals)}</span></li>'
        )
    out.append("</ul></div>")
    return "".join(out)


def render_typography(spec):
    ui, disp, weights = spec["ui_sizes"], spec["display_sizes"], spec["weights"]
    copy = spec["copy"]
    glyph_size = disp[0] if disp else ui[-1]
    weight_size = ui[min(2, len(ui) - 1)]
    sample_size = 16 if 16 in ui else ui[min(2, len(ui) - 1)]
    out = ['<p class="sec-note">The face pair and the scale: five UI sizes for interface and copy, up to three display sizes for h1 and h2 only, three weights at most. Values live in the token block.</p>']
    out.append('<div class="font-grid">')
    for font_key, tag, name, css_glyph, sample, is_fallback in (
        ("ui", "UI face", spec["fonts"]["ui_name"], "Aa Gg 0123", copy["sample"], False),
        ("mono", "Mono face", spec["fonts"]["mono_name"] or "System monospace", "Aa 01 --token", copy["mono"], spec["fonts"]["mono_fallback"]),
    ):
        weights_html = "".join(
            f'<li class="weight-item"><span class="weight-glyph fw-{w} font-{font_key}">Aa</span>'
            f'<span class="weight-label">{w} {WEIGHT_NAMES.get(w, "")}</span></li>'
            for w in weights
        )
        note = '<p class="font-note">No mono face in the spec; labels use the system monospace stack.</p>' if is_fallback else ""
        out.append(
            f'<article class="font-card"><div class="font-top"><span class="font-tag">{tag}</span>'
            f'<span class="font-name">{esc(name)}</span></div>{note}'
            f'<p class="font-glyph font-{font_key} {size_class(spec, glyph_size)}">{esc(css_glyph)}</p>'
            f'<p class="font-sample font-{font_key} {size_class(spec, sample_size)}">{esc(sample)}</p>'
            f'<ul class="weight-list">{weights_html}</ul></article>'
        )
    out.append("</div>")
    out.append('<h3 class="sub-head">Type scale</h3><p class="sub-note">UI roles carry labels, copy and controls; display roles are reserved for h1 and h2. Every row is set in real copy from the spec.</p>')
    out.append('<ul class="type-list">')
    for s in ui:
        out.append(f'<li class="type-row"><span class="type-label">UI {s:g}px</span><p class="type-spec {size_class(spec, s)}">{esc(copy["sample"])}</p></li>')
    for s in disp:
        out.append(f'<li class="type-row"><span class="type-label">Display {s:g}px</span><p class="type-spec {size_class(spec, s)}">{esc(copy["headline"])}</p></li>')
    out.append("</ul>")
    return "".join(out)


def render_shape(spec):
    out = ['<p class="sec-note">Spacing, radii and elevation are tokens, not one-off values. Radii stay to four steps; borders and focus rings are preferred over blurred shadows.</p>']
    out.append('<h3 class="sub-head">Spacing</h3><p class="sub-note">Bars show the value at 1:1 scale. Marketing sections may add 64 and 96; every other value comes from this list.</p>')
    bars = []
    for i, v in enumerate(spec["spacing"]):
        bars.append(
            f'<li class="space-row"><span class="space-label">space {i:02d} <b>{v:g}px</b></span>'
            f'<span class="space-track"><span class="space-bar" style="width: {v:g}px" aria-hidden="true"></span></span></li>'
        )
    out.append(f'<ul class="space-list">{"".join(bars)}</ul>')
    out.append('<h3 class="sub-head">Radii</h3><p class="sub-note">At most four radius steps. Controls use the control step, panels use the panel step, tags use the pill step.</p>')
    tiles = []
    for slug, val in spec["radii"]:
        tiles.append(
            f'<li class="radius-item"><div class="radius-tile r-{slug}" aria-hidden="true"></div>'
            f'<span class="radius-label">--radius-{esc(slug)} {esc(val)}</span></li>'
        )
    out.append(f'<ul class="radius-grid">{"".join(tiles)}</ul>')
    return "".join(out)


def input_field(idx, value, extra="", invalid=False, msg="", msg_kind="error", disabled=False):
    iid = f"ds-email-{idx}"
    desc = f"{iid}-msg" if msg else ""
    attrs = ""
    if invalid:
        attrs += ' aria-invalid="true"'
    if desc:
        attrs += f' aria-describedby="{desc}"'
    if disabled:
        attrs += " disabled"
    cls = "field-input" + (f" {extra}" if extra else "")
    msg_html = f'<p class="field-msg is-{msg_kind}" id="{desc}">{esc(msg)}</p>' if msg else ""
    return (
        f'<div class="field"><label class="field-label" for="{iid}">Email address</label>'
        f'<input class="{cls}" id="{iid}" type="email" value="{esc(value)}" autocomplete="email"{attrs}>'
        f'{msg_html}</div>'
    )


def state_cell(sample, label):
    return f'<li class="state"><div class="state-sample">{sample}</div><span class="state-label">{esc(label)}</span></li>'


def render_component(spec, name):
    if name == "button":
        cells = [
            state_cell('<button class="btn" type="button">Save changes</button>', "Default"),
            state_cell('<button class="btn is-hover" type="button">Save changes</button>', "Hover"),
            state_cell('<button class="btn is-press" type="button">Save changes</button>', "Pressed"),
            state_cell('<button class="btn is-focus" type="button">Save changes</button>', "Focus visible"),
            state_cell('<button class="btn" type="button" disabled>Save changes</button>', "Disabled"),
            state_cell('<button class="btn" type="button" aria-busy="true">Saving changes</button>', "Loading, aria-busy"),
        ]
        return (
            '<h3 class="sub-head">Button</h3>'
            '<p class="sub-note">Primary action. Hover, press and focus change tone or ring, never size. Disabled and loading keep the label visible.</p>'
            f'<ul class="state-grid">{"".join(cells)}</ul>'
        )
    if name == "input":
        cells = [
            state_cell(input_field("default", "nev@ceg.hu"), "Default"),
            state_cell(input_field("focus", "nev@ceg.hu", extra="is-focus"), "Focus visible"),
            state_cell(input_field("error", "nev@ceg", invalid=True, msg="Enter a full email address.", msg_kind="error"), "Error"),
            state_cell(input_field("ok", "nev@ceg.hu", msg="Address accepted.", msg_kind="ok"), "Success"),
            state_cell(input_field("disabled", "nev@ceg.hu", disabled=True), "Disabled"),
        ]
        return (
            '<h3 class="sub-head">Input</h3>'
            '<p class="sub-note">Label always visible, error and success messages tied to the field with aria-describedby. Focus ring appears on keyboard focus and on click.</p>'
            f'<ul class="state-grid">{"".join(cells)}</ul>'
        )
    if name == "badge":
        badges = [("Draft", "is-neutral"), ("Approved", "is-success"), ("Needs review", "is-warning"), ("Failed", "is-danger"), ("Synced", "is-info")]
        html_badges = "".join(
            f'<span class="badge"><span class="badge-dot {cls}" aria-hidden="true"></span>{esc(text)}</span>'
            for text, cls in badges
        )
        return (
            '<h3 class="sub-head">Badge</h3>'
            '<p class="sub-note">Status always pairs a dot with a word; colour never carries the state alone. Status hues are fixed and never act as a second brand colour.</p>'
            f'<div class="badge-row">{html_badges}</div>'
        )
    if name == "link":
        cells = [
            state_cell('<a class="link" href="#rules">Read the rules</a>', "Default"),
            state_cell('<a class="link is-hover" href="#rules">Read the rules</a>', "Hover"),
            state_cell('<a class="link is-focus" href="#rules">Read the rules</a>', "Focus visible"),
        ]
        return (
            '<h3 class="sub-head">Link</h3>'
            '<p class="sub-note">Main carries links and focus. Hover deepens the underline and tone; the focus ring stays visible on every background.</p>'
            f'<ul class="state-grid">{"".join(cells)}</ul>'
        )
    if name == "disclosure":
        return (
            '<h3 class="sub-head">Disclosure</h3>'
            '<p class="sub-note">Native details element with a stable summary row. Opening and closing animate 200 to 260ms in product pages and stay instant under reduced motion.</p>'
            '<details class="disclosure" open><summary>How does a token change reach every page?</summary>'
            '<p>A token or shared component change starts in the design system, gets a version and a log row in STYLE.md, then every page built from it is rebuilt and rechecked. One-off page feedback stays local until the same fix repeats or changes a shared rule.</p></details>'
        )
    return ""


def render_components(spec):
    out = ['<p class="sec-note">State examples use the tokens above: default, hover, press, focus, disabled, loading, error and success. Each state is labelled; nothing is wired to a script.</p>']
    for name in spec["components"]:
        out.append(render_component(spec, name))
    if not spec["components"]:
        out.append('<p class="empty-note">No component states selected in this version.</p>')
    return "".join(out)


def render_motion(spec):
    m = spec["motion"]
    out = ['<p class="sec-note">Motion is state feedback, not decoration. Duration tokens stay short; the reduced-motion path collapses transitions to instant and leaves every end state readable.</p>']
    out.append(
        '<ul class="token-row">'
        f'<li class="token-pill"><b>Fast</b> {esc(m["fast"])}</li>'
        f'<li class="token-pill"><b>Base</b> {esc(m["base"])}</li>'
        f'<li class="token-pill"><b>Ease</b> {esc(m["ease"])}</li>'
        '</ul>'
    )
    out.append(
        f'<button class="motion-track" type="button" aria-label="Motion preview, base transition {esc(m["base"])}">'
        '<span class="motion-chip" aria-hidden="true"></span></button>'
        '<p class="motion-note">Hover or focus the track to preview the base transition. Under prefers-reduced-motion the chip jumps to its end position and transitions run at 0.01ms. No looping animation, no layout property animated.</p>'
    )
    return "".join(out)


def render_variants(spec):
    disp = spec["display_sizes"]
    ui = spec["ui_sizes"]
    hero_size = disp[0] if disp else ui[-1]
    out = ['<p class="sec-note">Hero family and typography variants are compared before composition is locked. The chosen variant is marked and carried into the next design-system version.</p>']
    out.append('<h3 class="sub-head">Hero family variants</h3>')
    out.append('<p class="sub-note">Families come from the skills: split, product-first, centered, editorial, instrument, catalog-index. Compare at 1440 and 390, pick one, and record why.</p>')
    if spec["heroes"]:
        items = []
        for h in spec["heroes"]:
            chosen = h["id"] == spec["chosen_hero"]
            tag = '<span class="variant-tag">Selected</span>' if chosen else ""
            note = f'<p class="variant-note">{esc(h["note"])}</p>' if h["note"] else ""
            items.append(
                f'<li class="variant{" is-chosen" if chosen else ""}"><div class="variant-head">'
                f'<span class="variant-id">Variant {esc(h["id"])}</span>'
                f'<span class="variant-family">{esc(h["family"])}</span>{tag}</div>'
                f'<p class="variant-headline {size_class(spec, hero_size)}">{esc(h["headline"])}</p>{note}</li>'
            )
        out.append(f'<ul class="variant-list">{"".join(items)}</ul>')
        if not spec["chosen_hero"]:
            out.append('<p class="slot">No chosen hero recorded yet. Set chosenHero in design-system.json and carry it into the next sheet version.</p>')
    else:
        out.append('<p class="slot">No hero variants recorded in this version. Explore two or three families, then record them in heroVariants.</p>')

    out.append('<h3 class="sub-head">Typography variants</h3>')
    out.append('<p class="sub-note">Competing type treatments for the hero and headings, set in the real headline. The chosen treatment becomes a rule in the next version.</p>')
    if spec["types"]:
        items = []
        for t in spec["types"]:
            chosen = t["id"] == spec["chosen_type"]
            tag = '<span class="variant-tag">Selected</span>' if chosen else ""
            note = f'<p class="variant-note">{esc(t["note"])}</p>' if t["note"] else ""
            items.append(
                f'<li class="variant{" is-chosen" if chosen else ""}"><div class="variant-head">'
                f'<span class="variant-id">Variant {esc(t["id"])}</span>'
                f'<span class="variant-family">{esc(t["label"])}</span>{tag}</div>'
                f'<p class="tv-sample font-{t["font"]} {size_class(spec, t["size"])} fw-{t["weight"]}">{esc(t["sample"])}</p>{note}</li>'
            )
        out.append(f'<ul class="variant-list">{"".join(items)}</ul>')
        if not spec["chosen_type"]:
            out.append('<p class="slot">No chosen typography variant recorded yet. Set chosenType in design-system.json.</p>')
    else:
        out.append(
            f'<ul class="variant-list"><li class="variant"><div class="variant-head"><span class="variant-family">UI face baseline</span></div>'
            f'<p class="tv-sample font-ui {size_class(spec, hero_size)} fw-{spec["weights"][-1]}">{esc(spec["copy"]["headline"])}</p></li>'
            f'<li class="variant"><div class="variant-head"><span class="variant-family">Mono face baseline</span></div>'
            f'<p class="tv-sample font-mono {size_class(spec, hero_size)} fw-{spec["weights"][0]}">{esc(spec["copy"]["mono"])}</p></li></ul>'
            '<p class="slot">No typography variants recorded yet. Explore two or three treatments, then record the chosen one in typeVariants.</p>'
        )
    return "".join(out)


def render_rules(spec):
    out = ['<p class="sec-note">The taste header from STYLE.md as text: numeric rules, the feel words, habits the site replaces and patterns it refuses.</p>']
    if spec["rules"]:
        rules_html = "".join(f"<li>{esc(r)}</li>" for r in spec["rules"])
    else:
        rules_html = '<li class="empty-note">Not recorded in this version.</li>'
    out.append(f'<div class="card rules-card"><h3 class="card-title">Rules</h3><ol class="rule-list">{rules_html}</ol></div>')

    def list_html(items):
        if not items:
            return '<p class="empty-note">Not recorded in this version.</p>'
        return f'<ul class="item-list">{"".join(items)}</ul>'

    feels = list_html([f"<li>{esc(x)}</li>" for x in spec["feels"]])
    if spec["swaps"]:
        swap_items = []
        for s in spec["swaps"]:
            if s["kind"] == "pair":
                swap_items.append(
                    f'<li><span class="swap-from">{esc(s["from"])}</span> '
                    '<span class="swap-arrow" aria-hidden="true">&#8594;</span> '
                    f'<span class="swap-to">{esc(s["to"])}</span></li>'
                )
            else:
                swap_items.append(f"<li>{esc(s['text'])}</li>")
        swaps = f'<ul class="item-list">{"".join(swap_items)}</ul>'
    else:
        swaps = '<p class="empty-note">Not recorded in this version.</p>'
    avoid = list_html([f"<li>{esc(x)}</li>" for x in spec["avoid"]])
    out.append(
        '<div class="tri-grid">'
        f'<div class="card"><h3 class="card-title">Feels</h3>{feels}</div>'
        f'<div class="card"><h3 class="card-title">Swaps</h3>{swaps}</div>'
        f'<div class="card"><h3 class="card-title">Avoid</h3>{avoid}</div>'
        '</div>'
    )
    return "".join(out)


def render_changelog(spec):
    out = ['<p class="sec-note">One row per version. Every token, component or rule change gets a version, the feedback IDs it closes and a matching row in the STYLE.md version log; the previous HTML sheet stays on disk for revert.</p>']
    rows = []
    for row in spec["changelog"]:
        date = f'<span class="log-date">{esc(row["date"])}</span>' if row["date"] else ""
        fb = f'<span class="log-fb">Feedback {esc(", ".join(row["feedback"]))}</span>' if row["feedback"] else ""
        note = f'<span class="log-note">{esc(row["note"])}</span>' if row["note"] else ""
        rows.append(
            f'<li class="log-row"><span class="version-chip">{esc(row["version"])}</span>{date}{fb}{note}</li>'
        )
    out.append(f'<ul class="log-list">{"".join(rows)}</ul>')
    out.append(
        '<p class="slot" data-slot="changelog">Next version slot: add the new version row here and in the STYLE.md version log before changing tokens or shared components. Archive this file as design-system/'
        f'{esc(spec["version"])}.html and keep the previous sheet for comparison.</p>'
    )
    return "".join(out)


def render(spec, pal=None):
    pal = pal or palette_build(spec["main"])
    css = token_css(pal) + "\n" + custom_css(spec)

    h1_text = f'{spec["brand"]} design system'
    if len(h1_text.split()) > 7:
        h1_text = f'Design system {spec["version"]}'

    theme_attr = f' data-theme="{spec["mode"]}"' if spec["mode"] in ("light", "dark") else ""
    signature = ""
    if spec["signature"]:
        signature = f'<p class="signature"><span class="sig-label">Signature move</span>{esc(spec["signature"])}</p>'
    lead = spec["copy"]["summary"]

    toc = "".join(
        f'<li><a href="#{sid}">{i:02d} {esc(title)}</a></li>'
        for i, (sid, title) in enumerate(SECTIONS, 1)
    )
    bodies = {
        "palette": render_palette(spec, pal),
        "typography": render_typography(spec),
        "shape": render_shape(spec),
        "components": render_components(spec),
        "motion": render_motion(spec),
        "variants": render_variants(spec),
        "rules": render_rules(spec),
        "changelog": render_changelog(spec),
    }
    sections = "".join(
        f'<section class="sec" id="{sid}"><div class="wrap">{section_header(i, title)}{bodies[sid]}</div></section>'
        for i, (sid, title) in enumerate(SECTIONS, 1)
    )

    head = (
        "<!doctype html>\n"
        f'<html lang="{esc(spec["lang"])}"{theme_attr}>\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<meta name="description" content="{esc(lead)}">\n'
        f'<title>{esc(spec["brand"])} design system {esc(spec["version"])}</title>\n'
        f'<link rel="icon" href="{favicon_href(spec, pal)}">\n'
        f"<style>\n{css}</style>\n"
        "</head>\n"
    )
    body = (
        "<body>\n"
        '<a class="skip" href="#main">Skip to content</a>\n'
        '<header class="topbar"><div class="wrap topbar-inner">'
        f'<span class="brand-mark" aria-hidden="true">{esc(spec["glyph"])}</span>'
        f'<span class="brand-name">{esc(spec["brand"])}</span>'
        f'<span class="top-meta"><span class="chip chip-main">{esc(spec["version"])}</span>'
        f'<span class="chip">mode {esc(spec["mode"])}</span>'
        f'<span class="chip">status {esc(spec["status"])}</span></span>'
        "</div></header>\n"
        '<main id="main">\n'
        f'<div class="wrap intro"><h1 class="page-title">{esc(h1_text)}</h1>'
        f'<p class="lead">{esc(lead)}</p>{signature}</div>\n'
        f'<nav class="wrap toc-wrap" aria-label="Sheet sections"><ul class="toc">{toc}</ul></nav>\n'
        f"{sections}\n"
        "</main>\n"
        '<footer class="sheet-foot"><div class="wrap foot-inner">'
        f'<span>{esc(spec["brand"])} design system {esc(spec["version"])}</span>'
        '<span><code>design-system.json</code> compiled by <code>scripts/design_system.py</code></span>'
        "</div></footer>\n"
        "</body>\n</html>\n"
    )
    return head + body


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Compile a compact design-system JSON spec into a static design-system.html sheet.",
        epilog="Example: python3 scripts/design_system.py design-system.json --out design-system/v1.html",
    )
    ap.add_argument("spec", nargs="?", help="JSON spec path, or - for stdin")
    ap.add_argument("--out", "-o", default="-", help="output HTML path (default stdout)")
    ap.add_argument("--schema", action="store_true", help="print a starter design-system.json and exit")
    ap.add_argument("--version", help="override the version label from the spec")
    args = ap.parse_args(argv)

    if args.schema:
        print(json.dumps(starter_schema(), indent=2, ensure_ascii=False))
        return 0
    if not args.spec:
        ap.error("spec is required unless --schema is used")

    if args.spec == "-":
        raw = sys.stdin.read()
    else:
        if not os.path.isfile(args.spec):
            fail(f"spec file not found: {args.spec}")
        with open(args.spec, encoding="utf-8") as fh:
            raw = fh.read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        fail(f"invalid JSON in {args.spec}: {exc}")
    if args.version:
        if not isinstance(data, dict):
            fail("spec must be a JSON object")
        data["version"] = args.version

    spec = normalize_spec(data)
    pal = palette_build(spec["main"])
    doc = render(spec, pal)
    if args.out == "-":
        sys.stdout.write(doc)
    else:
        out_dir = os.path.dirname(os.path.abspath(args.out))
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(doc)
        rows = palette_report(pal)
        low = sum(1 for r in rows if r[4] == "LOW")
        print(f"design_system: wrote {args.out} ({spec['version']}, {spec['mode']}, {len(rows) - low}/{len(rows)} contrast pairs ok)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
