#!/usr/bin/env python3
"""Design board: five art-directed directions, comparison questions and a local editable board.

Replaces the old fixed five-template picker. The compact design.json is the
source of truth; frames and review.html are compiled from it. The editor server
delegates palette re-derivation to palette.py so there is still one palette source.

Usage:
  python3 scripts/design_board.py --schema
  python3 scripts/design_board.py init brief.json --out design/
  python3 scripts/design_board.py render design.json --out design/
  python3 scripts/design_board.py serve design.json --out design/
  python3 scripts/design_board.py apply design.json --answers answers.json --out design/
"""
from __future__ import annotations

import argparse
import copy
import html
import json
import os
import random
import re
import shutil
import sys
import threading
import time
from collections import OrderedDict
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from functools import partial
from urllib.parse import quote, unquote, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from palette import build as build_palette, css as palette_css  # noqa: E402
from scaffold import FONT_FAMILIES  # noqa: E402

SCHEMA_VERSION = 1
AXES = ["composition", "typography", "colour", "art", "artifact", "density", "motion", "copy"]
AXIS_LABELS = {
    "composition": "Composition",
    "typography": "Typography",
    "colour": "Colour",
    "art": "Art",
    "artifact": "Artifact",
    "density": "Density",
    "motion": "Motion",
    "copy": "Copy",
}
COMPOSITIONS = {
    "split-editorial": "Split editorial",
    "centered-stage": "Centered stage",
    "committed-field": "Committed field",
    "artifact-stage": "Artifact stage",
    "ledger-split": "Ledger split",
}
DISPLAY_STYLES = {
    "editorial": "Editorial display",
    "open": "Open display",
    "grotesk": "Grotesk display",
    "compact": "Compact display",
}
FIELDS = {
    "bg": "Neutral ground",
    "bg-subtle": "Quiet ground",
    "surface": "Surface ground",
    "tone-light": "Light brand tint",
    "tone-dark": "Deep brand shade",
    "main": "Main-colour field",
}
ACCENT_WEIGHTS = {"restrained": "Restrained accent", "visible": "Visible accent", "strong": "Strong accent"}
ARTIFACTS = {"phone": "Phone artifact", "card": "Card artifact", "none": "No artifact"}
DENSITIES = {"compact": "Compact", "comfortable": "Comfortable", "airy": "Airy"}
MOTIONS = {"instant": "Instant", "rise": "One rise", "fade": "One fade"}
RADII = {"tight": 8, "soft": 14, "round": 20}
ART_MODES = {"none", "scene", "image", "generate"}
ART_LAYOUTS = {"hero", "footer", "cover"}
SCENES = {"ridge", "field", "dunes", "riders", "ice", "botanical", "horizon", "clouds", "arch", "lantern"}
SCENE_ALIASES = {"botanical": "field", "horizon": "ridge", "clouds": "ridge", "arch": "dunes", "lantern": "ridge"}
ART_BRIEF_MODES = {"none", "optional", "scene", "image", "generate"}
TASK_TYPES = {"landing", "app", "component"}
SECTION_TYPES = {"rows", "steps", "split", "band", "pricing", "faq", "cta"}
BLOCK_NAMES = {"hero", "facts", "rows", "steps", "split", "band", "pricing", "faq", "cta", "app-form", "states", "footer"}
DEFAULT_FONTS = ["Instrument Sans", "Manrope", "DM Sans", "Bricolage Grotesque", "Geist"]
STYLE_BORDER_WIDTHS = {"none": "0px", "thin": "1px", "medium": "2px", "thick": "4px"}
STYLE_BORDER_COLORS = {
    "main": "main", "ink": "ink", "muted": "muted", "inverse": "inverse", "surface": "surface",
}
STYLE_ELEMENTS = {
    "headline": {
        "size": {"sm": 0.88, "md": 1.0, "lg": 1.12, "xl": 1.26},
        "weight": {"regular": 400, "medium": 500, "semibold": 600, "bold": 700},
        "lineHeight": {"tight": 1.02, "normal": 1.1, "loose": 1.24},
        "tracking": {"tight": "-.035em", "normal": "-.02em", "loose": "0em"},
        "tone": {"ink": "ink", "muted": "muted", "main": "main"},
    },
    "lead": {
        "size": {"sm": 0.92, "md": 1.0, "lg": 1.12},
        "weight": {"regular": 400, "medium": 500, "semibold": 600},
        "lineHeight": {"tight": 1.4, "normal": 1.55, "loose": 1.75},
        "tone": {"muted": "muted", "ink": "ink", "main": "main"},
    },
    "primary": {
        "tone": {"main": "main", "ink": "ink", "outline": "outline"},
        "radius": {"inherit": "var(--radius)", "square": "0px", "soft": "10px", "round": "20px", "pill": "999px"},
        "weight": {"medium": 500, "semibold": 600, "bold": 700},
        "background": {"main": "main", "ink": "ink", "surface": "surface", "tint": "tint", "transparent": "transparent"},
        "borderWidth": STYLE_BORDER_WIDTHS,
        "borderColor": STYLE_BORDER_COLORS,
    },
    "secondary": {
        "tone": {"underline": "underline", "outline": "outline", "solid": "solid"},
        "radius": {"inherit": "var(--radius)", "square": "0px", "soft": "10px", "round": "20px", "pill": "999px"},
        "weight": {"medium": 500, "semibold": 600, "bold": 700},
        "background": {"transparent": "transparent", "ink": "ink", "surface": "surface", "tint": "tint", "main": "main"},
        "borderWidth": STYLE_BORDER_WIDTHS,
        "borderColor": STYLE_BORDER_COLORS,
    },
    "artifact": {
        "radius": {"inherit": "var(--radius)", "square": "0px", "soft": "10px", "round": "20px"},
        "borderWidth": STYLE_BORDER_WIDTHS,
        "borderColor": {"main": "main", "ink": "ink", "muted": "muted", "inverse": "inverse"},
        "background": {"surface": "surface", "bg": "bg", "bg-subtle": "bg-subtle", "transparent": "transparent"},
        "padding": {"compact": "14px", "comfortable": "20px", "airy": "26px"},
    },
}
STYLE_VAR_MAP = {
    "headline": {"size": "--el-h1-scale", "weight": "--el-h1-weight", "lineHeight": "--el-h1-line", "tracking": "--el-h1-tracking"},
    "lead": {"size": "--el-lead-scale", "weight": "--el-lead-weight", "lineHeight": "--el-lead-line"},
    "primary": {"radius": "--el-primary-radius", "weight": "--el-primary-weight", "borderWidth": "--el-primary-border-w"},
    "secondary": {"radius": "--el-secondary-radius", "weight": "--el-secondary-weight", "borderWidth": "--el-secondary-border-w"},
    "artifact": {"radius": "--el-card-radius", "borderWidth": "--el-card-border-w", "padding": "--el-card-pad"},
}
STYLE_CLASS_MAP = {
    "headline": {"tone": "tone"},
    "lead": {"tone": "tone"},
    "primary": {"tone": "tone", "background": "bg", "borderColor": "border"},
    "secondary": {"tone": "tone", "background": "bg", "borderColor": "border"},
    "artifact": {"background": "bg", "borderColor": "border"},
}
MAIN_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
FOCAL_RE = re.compile(r"^\d{1,3}% \d{1,3}%$")
LOGO_BAD_RE = re.compile(
    r"<\s*script\b|\bon[a-z]+\s*=?|<\s*foreignObject\b|javascript\s*:"
    r"|href\s*=\s*[\"'][^\"']*(?:javascript\s*:|url\s*\()",
    re.I,
)
MAX_REFS = 8
MAX_REF_CHARS = 200
MAX_LOGO_BYTES = 4096
MAX_DIRECTION_CHARS = 160
MAX_FACT_CHARS = 200
MAX_SOURCE_CHARS = 120
MAX_WHERE_CHARS = 120
MAX_FACTS = 12
MAX_APP_LINES = 6
MAX_APP_FIELDS = 6
MAX_APP_FIELD_CHARS = 40
MAX_APP_LABEL_CHARS = 80
MAX_APP_TEXT_CHARS = 120
MAX_APP_NOTE_CHARS = 200
MAX_COPY_LEAD = 400
MAX_PROMPT = 500
MAX_ALT = 200

BLUEPRINTS = [
    {
        "name": "Split editorial",
        "composition": "split-editorial",
        "typography": {"display": "editorial", "align": "left"},
        "colour": {"field": "surface", "accentWeight": "visible"},
        "artifact": "phone",
        "density": "comfortable",
        "motion": "rise",
        "art": True,
    },
    {
        "name": "Centered stage",
        "composition": "centered-stage",
        "typography": {"display": "open", "align": "center"},
        "colour": {"field": "tone-light", "accentWeight": "strong"},
        "artifact": "card",
        "density": "airy",
        "motion": "fade",
        "art": True,
    },
    {
        "name": "Committed field",
        "composition": "committed-field",
        "typography": {"display": "compact", "align": "left"},
        "colour": {"field": "main", "accentWeight": "visible"},
        "artifact": "card",
        "density": "compact",
        "motion": "instant",
        "art": False,
    },
    {
        "name": "Artifact stage",
        "composition": "artifact-stage",
        "typography": {"display": "grotesk", "align": "left"},
        "colour": {"field": "bg-subtle", "accentWeight": "restrained"},
        "artifact": "phone",
        "density": "compact",
        "motion": "rise",
        "art": False,
    },
    {
        "name": "Ledger split",
        "composition": "ledger-split",
        "typography": {"display": "compact", "align": "left"},
        "colour": {"field": "tone-dark", "accentWeight": "restrained"},
        "artifact": "none",
        "density": "comfortable",
        "motion": "instant",
        "art": False,
    },
]

QUESTION_PROMPTS = {
    "composition": "Which composition should lead the primary screen?",
    "typography": "Which type voice and alignment should carry the page?",
    "colour": "Which colour atmosphere should sit behind the content?",
    "art": "How should the art backdrop appear in the first view?",
    "artifact": "How much of the real product artifact should the hero show?",
    "density": "How dense should the primary screen feel?",
    "motion": "What entrance motion, if any, should the first view use?",
    "copy": "Which copy variants should lead?",
}


# --------------------------------------------------------------------------- utils

def esc(value) -> str:
    return html.escape(str(value), quote=True)


def words(value: str) -> int:
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'-]*", value or ""))


def as_list(value):
    return value if isinstance(value, list) else []


def json_safe(value) -> str:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=False)
        .replace("</", "<\\/")
        .replace("#", "\\u0023")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def canonical(value) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False)


# --------------------------------------------------------------------------- validation

def _validate_copy(copy, label, errs):
    if not isinstance(copy, dict):
        errs.append(f"{label} must be an object with headline, lead and primary")
        return
    for key in ("headline", "lead", "primary"):
        if not isinstance(copy.get(key), str) or not copy[key].strip():
            errs.append(f"{label}.{key} must be a non-empty string")
    if isinstance(copy.get("headline"), str):
        n = words(copy["headline"])
        if n > 12:
            errs.append(f"{label}.headline has {n} words; keep it to 3-7 (max 12)")
        elif n < 2:
            errs.append(f"{label}.headline is too short; use 3-7 words")
    if isinstance(copy.get("lead"), str) and len(copy["lead"].strip()) > MAX_COPY_LEAD:
        errs.append(f"{label}.lead is too long; keep it under {MAX_COPY_LEAD} chars")
    for key, limit in (("primary", 48), ("secondary", 48)):
        value = copy.get(key)
        if value is None:
            continue
        if not isinstance(value, str):
            errs.append(f"{label}.{key} must be a string")
        elif len(value.strip()) > limit:
            errs.append(f"{label}.{key} is too long; keep it to {limit} chars")


def _validate_art(art, label, errs, brief_kind=False):
    if not isinstance(art, dict):
        errs.append(f"{label} must be an object")
        return
    mode = art.get("mode", "none")
    allowed = ART_BRIEF_MODES if brief_kind else ART_MODES
    if mode not in allowed:
        errs.append(f"{label}.mode must be one of: {', '.join(sorted(allowed))}")
    scene = art.get("scene")
    if scene is not None and (not isinstance(scene, str) or scene not in SCENES):
        errs.append(f"{label}.scene must be one of: {', '.join(sorted(SCENES))}")
    layout = art.get("layout")
    if layout not in (None, "") and (not isinstance(layout, str) or layout not in ART_LAYOUTS):
        errs.append(f"{label}.layout must be one of: {', '.join(sorted(ART_LAYOUTS))}")
    asset = art.get("asset")
    if asset is not None and (not isinstance(asset, str) or len(asset) > 240):
        errs.append(f"{label}.asset must be a path string under 240 chars")
    if brief_kind and mode == "image" and not (isinstance(asset, str) and asset.strip()):
        errs.append(f"{label}.asset is required when mode is image")
    prompt = art.get("prompt")
    if prompt is not None:
        if not isinstance(prompt, str):
            errs.append(f"{label}.prompt must be a string")
        elif len(prompt) > MAX_PROMPT:
            errs.append(f"{label}.prompt is too long; keep it under {MAX_PROMPT} chars")
    focal = art.get("focal")
    if focal is not None and (not isinstance(focal, str) or not FOCAL_RE.match(focal)):
        errs.append(f"{label}.focal must look like '50% 40%'")
    alt = art.get("alt")
    if alt is not None:
        if not isinstance(alt, str):
            errs.append(f"{label}.alt must be a string")
        elif len(alt) > MAX_ALT:
            errs.append(f"{label}.alt is too long; keep it under {MAX_ALT} chars")
    fallback = art.get("fallback")
    if fallback is not None and fallback not in ("", "scene"):
        errs.append(f"{label}.fallback must be '' or 'scene'")


def _validate_task(task, errs, label="task"):
    if not isinstance(task, dict):
        errs.append(f"{label} must be an object")
        return
    ttype = task.get("type", "landing")
    if ttype not in TASK_TYPES:
        errs.append(f"{label}.type must be one of: {', '.join(sorted(TASK_TYPES))}")
    screens = task.get("screens", [])
    if not isinstance(screens, list):
        errs.append(f"{label}.screens must be a list")
    else:
        for i, screen in enumerate(screens):
            if not isinstance(screen, dict):
                errs.append(f"{label}.screens[{i}] must be an object")
                continue
            if not isinstance(screen.get("id", f"screen-{i}"), str) or not str(screen.get("id", "")).strip():
                errs.append(f"{label}.screens[{i}].id must be a non-empty string")
            if not isinstance(screen.get("label", ""), str):
                errs.append(f"{label}.screens[{i}].label must be a string")
            blocks = screen.get("blocks", [])
            if not isinstance(blocks, list) or any(not isinstance(b, str) or b not in BLOCK_NAMES for b in blocks):
                errs.append(f"{label}.screens[{i}].blocks must use: {', '.join(sorted(BLOCK_NAMES))}")
    states = task.get("states", [])
    if not isinstance(states, list):
        errs.append(f"{label}.states must be a list")
    else:
        for i, state in enumerate(states):
            if not isinstance(state, dict):
                errs.append(f"{label}.states[{i}] must be an object")
                continue
            sid = state.get("id", f"state-{i}")
            if not isinstance(sid, str) or not re.match(r"^[a-zA-Z0-9_-]+$", sid):
                errs.append(f"{label}.states[{i}].id must use letters, digits, - or _")
            for key in ("label", "title", "body", "action"):
                value = state.get(key)
                if value is None and key == "action":
                    continue
                if not isinstance(value, str) or not value.strip():
                    errs.append(f"{label}.states[{i}].{key} must be a non-empty string")
                elif len(value.strip()) > (MAX_APP_TEXT_CHARS if key in ("title", "body") else MAX_APP_LABEL_CHARS):
                    errs.append(f"{label}.states[{i}].{key} is too long")


def validate_brief(brief) -> list:
    errs = []
    if not isinstance(brief, dict):
        return ["brief must be a JSON object"]
    for key in ("brand", "main", "headline", "lead", "primary"):
        if not isinstance(brief.get(key), str) or not brief[key].strip():
            errs.append(f"missing required field: {key}")
    if isinstance(brief.get("main"), str) and not MAIN_RE.match(brief["main"]):
        errs.append("main must be a 6-digit hex colour, e.g. #2563EB")
    mode = brief.get("mode", "system")
    if mode not in ("system", "light", "dark"):
        errs.append("mode must be system, light or dark")
    lang = brief.get("lang", "en")
    if not re.match(r"^[a-z]{2}(-[A-Za-z]{2,8})?$", str(lang)):
        errs.append("lang must be a language tag such as en or hu")
    if isinstance(brief.get("headline"), str):
        n = words(brief["headline"])
        if n > 12:
            errs.append(f"headline has {n} words; keep it to 3-7 (max 12)")
        if n < 2:
            errs.append("headline is too short; use 3-7 words")
    if isinstance(brief.get("primary"), str) and len(brief["primary"]) > 48:
        errs.append("primary label is too long; use 1-3 words")
    for key in ("adjectives", "avoid"):
        value = brief.get(key, [])
        if not isinstance(value, list) or any(not isinstance(x, str) for x in value):
            errs.append(f"{key} must be a list of strings")
    font = brief.get("font")
    if font is not None and (not isinstance(font, str) or font not in FONT_FAMILIES):
        errs.append("font must be one of: " + ", ".join(FONT_FAMILIES))
    refs = brief.get("references")
    if refs is not None:
        if not isinstance(refs, list) or any(not isinstance(x, str) for x in refs):
            errs.append("references must be a list of strings")
        elif len(refs) > MAX_REFS:
            errs.append(f"references allows at most {MAX_REFS} entries")
        else:
            for i, ref in enumerate(refs):
                if not ref.strip():
                    errs.append(f"references[{i}] must be a non-empty string")
                elif len(ref.strip()) > MAX_REF_CHARS:
                    errs.append(f"references[{i}] is too long; keep it to {MAX_REF_CHARS}")
    logo = brief.get("logo")
    if logo is not None:
        if not isinstance(logo, str) or not logo.strip():
            errs.append("logo must be a non-empty inline SVG string")
        else:
            size = len(logo.encode("utf-8"))
            if size > MAX_LOGO_BYTES:
                errs.append(f"logo is {size} bytes; keep it at or under {MAX_LOGO_BYTES} bytes")
            if not re.search(r"<svg\b", logo, re.I) or not re.search(r"</svg\s*>", logo, re.I):
                errs.append("logo must be a complete inline <svg> element")
            if LOGO_BAD_RE.search(logo):
                errs.append("logo contains disallowed content (script, event handler, foreignObject, javascript or url)")
    app = brief.get("app")
    if app is not None:
        if not isinstance(app, dict):
            errs.append("app must be an object with label, fields and/or lines")
        else:
            for key in ("label", "meta", "action", "altAction", "note"):
                if key in app and app[key] is not None:
                    if not isinstance(app[key], str) or not app[key].strip():
                        errs.append(f"app.{key} must be a non-empty string")
                    else:
                        limit = {"label": MAX_APP_LABEL_CHARS, "meta": MAX_APP_TEXT_CHARS,
                                 "action": 48, "altAction": 48, "note": MAX_APP_NOTE_CHARS}[key]
                        if len(app[key].strip()) > limit:
                            errs.append(f"app.{key} is too long; keep it to {limit} chars")
            fields = app.get("fields", [])
            if not isinstance(fields, list) or any(not isinstance(x, str) for x in fields):
                errs.append("app.fields must be a list of strings")
            elif len(fields) > MAX_APP_FIELDS:
                errs.append(f"app.fields allows at most {MAX_APP_FIELDS} labels")
            else:
                for i, field in enumerate(fields):
                    if not field.strip():
                        errs.append(f"app.fields[{i}] must be a non-empty string")
                    elif len(field.strip()) > MAX_APP_FIELD_CHARS:
                        errs.append(f"app.fields[{i}] is too long")
            lines = app.get("lines", [])
            if not isinstance(lines, list) or any(not isinstance(x, str) for x in lines):
                errs.append("app.lines must be a list of strings")
            elif len(lines) > MAX_APP_LINES:
                errs.append(f"app.lines allows at most {MAX_APP_LINES} lines")
    if brief.get("differentiator") is not None:
        value = brief["differentiator"]
        if not isinstance(value, str) or not value.strip():
            errs.append("differentiator must be a non-empty string")
        elif len(value.strip()) > MAX_DIRECTION_CHARS:
            errs.append(f"differentiator is too long; keep it to {MAX_DIRECTION_CHARS}")
    five, alias = brief.get("fiveSecond"), brief.get("five_second")
    if five is not None and alias is not None and five != alias:
        errs.append("fiveSecond and five_second are aliases; pass one (or the same value)")
    if five is not None:
        if not isinstance(five, str) or not five.strip():
            errs.append("fiveSecond must be a non-empty string")
        elif len(five.strip()) > MAX_DIRECTION_CHARS:
            errs.append(f"fiveSecond is too long; keep it to {MAX_DIRECTION_CHARS}")
    elif alias is not None:
        if not isinstance(alias, str) or not alias.strip():
            errs.append("five_second must be a non-empty string")
        elif len(alias.strip()) > MAX_DIRECTION_CHARS:
            errs.append(f"five_second is too long; keep it to {MAX_DIRECTION_CHARS}")
    facts = brief.get("facts")
    if facts is not None:
        if not isinstance(facts, list):
            errs.append("facts must be a list of {fact, source} objects")
        elif len(facts) > MAX_FACTS:
            errs.append(f"facts allows at most {MAX_FACTS} entries (got {len(facts)})")
        else:
            for i, fact in enumerate(facts):
                if not isinstance(fact, dict):
                    errs.append(f"facts[{i}] must be an object with fact and source")
                    continue
                for key, limit in (("fact", MAX_FACT_CHARS), ("source", MAX_SOURCE_CHARS)):
                    value = fact.get(key)
                    if not isinstance(value, str) or not value.strip():
                        errs.append(f"facts[{i}].{key} must be a non-empty string")
                    elif len(value.strip()) > limit:
                        errs.append(f"facts[{i}].{key} is too long; keep it to {limit}")
                where = fact.get("where")
                if where is not None:
                    if not isinstance(where, str):
                        errs.append(f"facts[{i}].where must be a string")
                    elif len(where.strip()) > MAX_WHERE_CHARS:
                        errs.append(f"facts[{i}].where is too long")
    if "task" in brief and brief.get("task") is not None:
        _validate_task(brief["task"], errs, "task")
    sections = brief.get("sections")
    if sections is not None:
        if not isinstance(sections, list):
            errs.append("sections must be a list")
        elif len(sections) > 12:
            errs.append("sections allows at most 12 entries")
        else:
            for i, sec in enumerate(sections):
                if not isinstance(sec, dict):
                    errs.append(f"sections[{i}] must be an object")
                    continue
                stype = sec.get("type")
                if stype not in SECTION_TYPES:
                    errs.append(f"sections[{i}].type must be one of: {', '.join(sorted(SECTION_TYPES))}")
                    continue
                if not isinstance(sec.get("title"), str) or not sec["title"].strip():
                    errs.append(f"sections[{i}].title must be a non-empty string")
                items = sec.get("items")
                if stype in ("rows", "steps", "pricing", "faq") and (not isinstance(items, list) or not items):
                    errs.append(f"sections[{i}].items must be a non-empty list")
                if stype == "cta" and not isinstance(sec.get("action", ""), str):
                    errs.append(f"sections[{i}].action must be a string")
                if stype in ("split", "band"):
                    bullets = sec.get("bullets" if stype == "split" else "points", [])
                    if not isinstance(bullets, list) or any(not isinstance(x, str) for x in bullets):
                        errs.append(f"sections[{i}].bullets/points must be a list of strings")
    if brief.get("art") is not None:
        _validate_art(brief["art"], "art", errs, brief_kind=True)
    return errs


def _validate_axis_value(axis, value, label, errs):
    if axis == "composition":
        if value not in COMPOSITIONS:
            errs.append(f"{label}.composition must be one of: {', '.join(COMPOSITIONS)}")
    elif axis == "typography":
        if not isinstance(value, dict):
            errs.append(f"{label}.typography must be an object")
            return
        if value.get("font") not in FONT_FAMILIES:
            errs.append(f"{label}.typography.font must be one of the supported fonts")
        if value.get("display") not in DISPLAY_STYLES:
            errs.append(f"{label}.typography.display must be one of: {', '.join(DISPLAY_STYLES)}")
        if value.get("align") not in ("left", "center"):
            errs.append(f"{label}.typography.align must be left or center")
    elif axis == "colour":
        if not isinstance(value, dict):
            errs.append(f"{label}.colour must be an object")
            return
        if not isinstance(value.get("main"), str) or not MAIN_RE.match(value["main"]):
            errs.append(f"{label}.colour.main must be a 6-digit hex colour")
        if value.get("field") not in FIELDS:
            errs.append(f"{label}.colour.field must be one of: {', '.join(FIELDS)}")
        if value.get("mode", "system") not in ("system", "light", "dark"):
            errs.append(f"{label}.colour.mode must be system, light or dark")
        if value.get("accentWeight") not in ACCENT_WEIGHTS:
            errs.append(f"{label}.colour.accentWeight must be one of: {', '.join(ACCENT_WEIGHTS)}")
        if not isinstance(value.get("tonal", False), bool):
            errs.append(f"{label}.colour.tonal must be a boolean")
    elif axis == "art":
        _validate_art(value, f"{label}.art", errs)
    elif axis == "artifact":
        if value not in ARTIFACTS:
            errs.append(f"{label}.artifact must be one of: {', '.join(ARTIFACTS)}")
    elif axis == "density":
        if value not in DENSITIES:
            errs.append(f"{label}.density must be one of: {', '.join(DENSITIES)}")
    elif axis == "motion":
        if value not in MOTIONS:
            errs.append(f"{label}.motion must be one of: {', '.join(MOTIONS)}")
    elif axis == "copy":
        _validate_copy(value, f"{label}.copy", errs)


def validate_design(design) -> list:
    errs = []
    if not isinstance(design, dict):
        return ["design must be a JSON object"]
    if design.get("schema") != SCHEMA_VERSION:
        errs.append(f"schema must be {SCHEMA_VERSION}")
    if design.get("axes") != AXES:
        errs.append("axes must match the fixed axis list")
    if not isinstance(design.get("brief"), dict):
        errs.append("brief is missing")
    else:
        errs.extend("brief: " + e for e in validate_brief(design["brief"]))
    if not isinstance(design.get("task"), dict):
        errs.append("task is missing")
    else:
        _validate_task(design["task"], errs, "task")
    directions = design.get("directions")
    if not isinstance(directions, list) or len(directions) != 5:
        errs.append("directions must contain exactly five candidates")
        return errs
    ids = []
    for i, direction in enumerate(directions):
        label = f"directions[{i}]"
        if not isinstance(direction, dict):
            errs.append(f"{label} must be an object")
            continue
        did = direction.get("id")
        if not isinstance(did, str) or not did.strip():
            errs.append(f"{label}.id must be a non-empty string")
        else:
            ids.append(did)
        if not isinstance(direction.get("name"), str) or not direction["name"].strip():
            errs.append(f"{label}.name must be a non-empty string")
        if not isinstance(direction.get("summary"), str):
            errs.append(f"{label}.summary must be a string")
        for axis in AXES:
            if axis not in direction:
                errs.append(f"{label}.{axis} is missing")
            else:
                _validate_axis_value(axis, direction[axis], label, errs)
    if len(ids) != len(set(ids)):
        errs.append("direction ids must be unique")
    if len(directions) == 5:
        for i in range(5):
            for j in range(i + 1, 5):
                a, b = directions[i], directions[j]
                if any(axis not in a or axis not in b for axis in AXES):
                    continue
                differing = sum(1 for axis in AXES if canonical(a[axis]) != canonical(b[axis]))
                if differing < 2:
                    errs.append(f"directions {a.get('id')} and {b.get('id')} differ on fewer than two axes")
    questions = design.get("questions")
    if questions is not None:
        if not isinstance(questions, list) or len(questions) > 5:
            errs.append("questions must be a list of at most five")
        else:
            for q in questions:
                if not isinstance(q, dict) or q.get("axis") not in AXES or not isinstance(q.get("options"), list) or not q["options"]:
                    errs.append("questions entries need axis and non-empty options")
    return errs


# --------------------------------------------------------------------------- seeding / comparison

def infer_task(brief):
    task = copy.deepcopy(brief.get("task")) if isinstance(brief.get("task"), dict) else {}
    if not task:
        if brief.get("app"):
            task = {"type": "landing", "screens": [], "states": []}
        else:
            task = {"type": "landing", "screens": [], "states": []}
    task.setdefault("type", "landing")
    if not isinstance(task.get("screens"), list):
        task["screens"] = []
    if not isinstance(task.get("states"), list):
        task["states"] = []
    if not task["screens"]:
        blocks = ["hero", "facts"] + [s.get("type") for s in (brief.get("sections") or []) if s.get("type") in SECTION_TYPES]
        task["screens"] = [{"id": "home", "label": "Landing" if task["type"] == "landing" else "Primary screen", "blocks": blocks}]
    return task


def detect_scene(brief):
    text = " ".join(
        as_list(brief.get("adjectives")) + as_list(brief.get("references"))
        + [str((brief.get("art") or {}).get("prompt", "")), str((brief.get("art") or {}).get("scene", ""))]
    ).lower()
    if any(word in text for word in ("penguin", "iceberg", "arctic", "polar", "glacier", "ice shelf")):
        return "ice"
    if any(word in text for word in ("caravan", "expedition", "outrider", "riders", "sunburst")):
        return "riders"
    if any(word in text for word in ("dune", "desert", "sand", "walker", "wanderer")):
        return "dunes"
    if any(word in text for word in ("field", "wheat", "meadow", "pasture", "harvest", "horse", "rider", "garden", "botanical", "watercolor", "plant", "leaf", "leaves", "specimen", "floral")):
        return "field"
    if any(word in text for word in ("mountain", "alpine", "ridge", "peak", "cliff", "highland", "storm")):
        return "ridge"
    if any(word in text for word in ("cloud", "sky", "dream", "night", "candle", "lantern")):
        return "ridge"
    if any(word in text for word in ("arch", "window", "door")):
        return "dunes"
    return "ridge"


def _art_factory(brief, use_it):
    pref = brief.get("art") or {}
    if not use_it or pref.get("mode", "none") == "none":
        return {"mode": "none", "scene": None, "layout": "", "asset": "", "prompt": "", "focal": "50% 50%", "alt": "", "fallback": ""}
    prompt = str(pref.get("prompt") or "").strip()
    focal = pref.get("focal") or "50% 50%"
    alt = str(pref.get("alt") or "").strip()
    asset = str(pref.get("asset") or "").strip()
    scene = pref.get("scene") if pref.get("scene") in SCENES else detect_scene(brief)
    layout = pref.get("layout") if pref.get("layout") in ART_LAYOUTS else ""
    mode = pref.get("mode", "optional")
    fallback = pref.get("fallback") if pref.get("fallback") in ("", "scene") else ""
    if mode == "image" and asset:
        return {"mode": "image", "scene": scene, "layout": layout, "asset": asset, "prompt": prompt, "focal": focal, "alt": alt, "fallback": fallback}
    if mode == "generate":
        return {"mode": "generate", "scene": scene, "layout": layout, "asset": asset, "prompt": prompt, "focal": focal, "alt": alt, "fallback": fallback or "scene"}
    if mode == "scene" or prompt:
        return {"mode": "scene", "scene": scene, "layout": layout, "asset": "", "prompt": prompt, "focal": focal, "alt": alt, "fallback": ""}
    return {"mode": "none", "scene": None, "layout": "", "asset": "", "prompt": "", "focal": "50% 50%", "alt": "", "fallback": ""}


def seed_design(brief) -> dict:
    errs = validate_brief(brief)
    if errs:
        raise ValueError("; ".join(errs))
    brief = copy.deepcopy(brief)
    task = infer_task(brief)
    copy_block = {
        "headline": brief["headline"].strip(),
        "lead": brief["lead"].strip(),
        "primary": brief["primary"].strip(),
        "secondary": (brief.get("secondary") or "").strip(),
    }
    font = brief.get("font")
    art_pref = brief.get("art") or {}
    art_live = art_pref.get("mode", "none") != "none"
    directions = []
    for idx, bp in enumerate(BLUEPRINTS):
        direction_font = font or DEFAULT_FONTS[idx % len(DEFAULT_FONTS)]
        art = _art_factory(brief, art_live and bp["art"])
        artifact = bp["artifact"]
        if task.get("type") in ("app", "component") and artifact == "none":
            artifact = "card"
        if artifact == "phone" and not brief.get("app"):
            artifact = "card"
        directions.append({
            "id": f"direction-{idx + 1}",
            "name": bp["name"],
            "summary": f"{COMPOSITIONS[bp['composition']]} with {DISPLAY_STYLES[bp['typography']['display']].lower()}, {FIELDS[bp['colour']['field']].lower()} and {ARTIFACTS[artifact].lower()}.",
            "composition": bp["composition"],
            "typography": {"font": direction_font, "display": bp["typography"]["display"], "align": bp["typography"]["align"]},
            "colour": {
                "main": brief["main"],
                "field": bp["colour"]["field"],
                "mode": brief.get("mode", "system"),
                "accentWeight": bp["colour"]["accentWeight"],
                "tonal": bool(brief.get("tonal", False)),
            },
            "art": art,
            "artifact": artifact,
            "density": bp["density"],
            "motion": bp["motion"],
            "copy": copy.deepcopy(copy_block),
        })
    design = {
        "schema": SCHEMA_VERSION,
        "brief": brief,
        "task": task,
        "axes": list(AXES),
        "directions": directions,
        "questions": [],
        "selection": {"base": "direction-1", "axes": {}},
    }
    design["questions"] = compare_directions(design)
    return design


def score_direction(brief, direction) -> int:
    text = " ".join(as_list(brief.get("adjectives")) + as_list(brief.get("references"))).lower()
    score = 0
    if any(word in text for word in ("editorial", "magazine", "field guide", "gallery", "specimen")):
        score += 2 if direction["composition"] in ("split-editorial", "ledger-split") else 0
        score += 2 if direction["typography"]["display"] == "editorial" else 0
        score += 1 if direction["colour"]["field"] == "surface" else 0
    if any(word in text for word in ("calm", "quiet", "restrained", "gentle", "soft")):
        score += 1 if direction["density"] in ("comfortable", "airy") else 0
        score += 1 if direction["motion"] == "instant" else 0
        score += 1 if direction["colour"]["accentWeight"] == "restrained" else 0
    if any(word in text for word in ("dense", "compact", "precise", "workbench", "focused", "fast", "tool")):
        score += 2 if direction["density"] == "compact" else 0
        score += 1 if direction["typography"]["display"] == "compact" else 0
        score += 1 if direction["composition"] in ("ledger-split", "artifact-stage") else 0
    if any(word in text for word in ("playful", "rounded", "warm", "bold", "confident", "inviting")):
        score += 2 if direction["composition"] == "centered-stage" else 0
        score += 1 if direction["colour"]["field"] == "tone-light" else 0
        score += 1 if direction["colour"]["accentWeight"] == "strong" else 0
    if any(word in text for word in ("illustration", "watercolor", "photo", "scene", "botanical", "image", "art")):
        score += 1 if direction["art"]["mode"] != "none" else 0
    if direction["art"]["mode"] == "none" and (brief.get("art") or {}).get("mode") == "none":
        score += 1
    return score


def axis_value_label(axis, value, design=None) -> str:
    if axis == "composition":
        return COMPOSITIONS.get(value, str(value))
    if axis == "typography":
        if not isinstance(value, dict):
            return str(value)
        return f"{DISPLAY_STYLES.get(value.get('display'), value.get('display'))}, {value.get('align', 'left')} aligned, {value.get('font', '')}"
    if axis == "colour":
        if not isinstance(value, dict):
            return str(value)
        return f"{FIELDS.get(value.get('field'), value.get('field'))}, {ACCENT_WEIGHTS.get(value.get('accentWeight'), value.get('accentWeight'))}, {value.get('mode', 'system')}"
    if axis == "art":
        if not isinstance(value, dict):
            return str(value)
        mode = value.get("mode", "none")
        if mode == "none":
            return "No backdrop"
        if mode == "image":
            return f"Local image backdrop, {Path(str(value.get('asset') or '')).name or 'asset'}"
        if mode == "generate":
            return "Generated-art prompt, SVG/CSS fallback until asset arrives"
        return f"{str(value.get('scene') or 'botanical').capitalize()} scene backdrop"
    if axis == "artifact":
        return ARTIFACTS.get(value, str(value))
    if axis == "density":
        return DENSITIES.get(value, str(value))
    if axis == "motion":
        return MOTIONS.get(value, str(value))
    if axis == "copy":
        if not isinstance(value, dict):
            return str(value)
        return f"{value.get('headline', '')}, {value.get('primary', '')}"
    return str(value)


def compare_directions(design) -> list:
    directions = design.get("directions") or []
    axes = design.get("axes") or AXES
    if not directions:
        return []
    brief = design.get("brief") or {}
    scores = {d.get("id"): score_direction(brief, d) for d in directions}
    best_id = max((d.get("id") for d in directions), key=lambda did: scores.get(did, 0))
    differing = []
    for axis in axes:
        values = {canonical(d.get(axis)) for d in directions}
        if len(values) > 1:
            differing.append(axis)
    chosen = differing[:5]
    questions = []
    for number, axis in enumerate(chosen, 1):
        groups = OrderedDict()
        for direction in directions:
            key = canonical(direction.get(axis))
            groups.setdefault(key, {"value": copy.deepcopy(direction.get(axis)), "from": []})
            groups[key]["from"].append(direction["id"])
        options = []
        for key, group in groups.items():
            options.append({
                "value": group["value"],
                "label": axis_value_label(axis, group["value"], design),
                "from": group["from"],
                "recommended": False,
            })
        rec_index = next((i for i, option in enumerate(options) if best_id in option["from"]), 0)
        options[rec_index]["recommended"] = True
        questions.append({
            "id": f"q-{number}-{axis}",
            "number": number,
            "axis": axis,
            "title": AXIS_LABELS.get(axis, axis),
            "prompt": QUESTION_PROMPTS.get(axis, f"Which {axis} should lead?"),
            "options": options,
            "recommended": rec_index,
            "why": "Recommended from the brief's adjectives, references and available local assets; choose another option or mix sources below.",
        })
    return questions


# --------------------------------------------------------------------------- selection / coherence

def _find_direction(design, direction_id):
    for direction in design.get("directions") or []:
        if direction.get("id") == direction_id:
            return direction
    return None


def _asset_exists(base_dir, asset):
    if not asset:
        return False
    path = Path(asset)
    return path.is_file() if path.is_absolute() else (Path(base_dir) / path).is_file()


def resolve_selection(design, selection=None, edits=None, base_dir=None):
    if not isinstance(design, dict):
        return {}, [{"code": "design/invalid", "message": "design must be an object"}]
    base_dir = Path(base_dir) if base_dir else Path(".")
    selection = selection if isinstance(selection, dict) else {}
    edits = edits if isinstance(edits, dict) else {}
    directions = design.get("directions") or []
    dir_map = {d.get("id"): d for d in directions if isinstance(d, dict)}
    conflicts = []

    def conflict(code, message):
        conflicts.append({"code": code, "message": message})

    requested_base = selection.get("base")
    base_id = requested_base if requested_base in dir_map else None
    if requested_base is None:
        conflict("selection/missing-base", "Pick a base direction before applying answers.")
    elif base_id is None:
        conflict("selection/unknown-direction", f"Base direction {requested_base!r} does not exist.")
    if base_id is None:
        base_id = next(iter(dir_map), None) or "direction-1"
    base_dir_obj = dir_map.get(base_id) or directions[0]

    raw_axes = selection.get("axes") if isinstance(selection.get("axes"), dict) else {}
    sources = {}
    values = {}
    for axis in AXES:
        source = raw_axes.get(axis, base_id)
        if isinstance(source, dict):
            source = source.get("from", base_id)
        if source not in dir_map:
            conflict("selection/unknown-direction", f"Property source for {axis} is {source!r}, which does not exist.")
            source = base_id
        sources[axis] = source
        values[axis] = copy.deepcopy(dir_map.get(source, base_dir_obj).get(axis))

    # Copy edits
    copy_edits = edits.get("copy") if isinstance(edits.get("copy"), dict) else {}
    if copy_edits:
        for key, value in copy_edits.items():
            if key not in ("headline", "lead", "primary", "secondary"):
                continue
            if not isinstance(value, str):
                conflict("copy/invalid", f"copy.{key} must be a string.")
                continue
            value = value.strip()
            if key in ("headline", "lead", "primary") and not value:
                conflict("copy/missing", f"copy.{key} cannot be empty.")
                continue
            if key == "headline":
                n = words(value)
                if n > 12:
                    conflict("copy/headline-long", f"copy.headline has {n} words; keep it to 3-7 (max 12).")
                    continue
                if n < 2:
                    conflict("copy/headline-short", "copy.headline is too short; use 3-7 words.")
                    continue
            if key == "lead" and len(value) > MAX_COPY_LEAD:
                conflict("copy/lead-long", f"copy.lead is too long; keep it under {MAX_COPY_LEAD} chars.")
                continue
            if key in ("primary", "secondary") and len(value) > 48:
                conflict("copy/label-long", f"copy.{key} is too long; keep it to 48 chars.")
                continue
            values["copy"][key] = value

    # Typography edits
    typo_edits = edits.get("typography") if isinstance(edits.get("typography"), dict) else {}
    for key, value in typo_edits.items():
        if key == "font":
            if value not in FONT_FAMILIES:
                conflict("typography/font-unsupported", f"Font {value!r} is not in the supported list: {', '.join(FONT_FAMILIES)}.")
            else:
                values["typography"]["font"] = value
        elif key == "display":
            if value not in DISPLAY_STYLES:
                conflict("typography/display-unsupported", f"Display style {value!r} is not supported.")
            else:
                values["typography"]["display"] = value
        elif key == "align":
            if value not in ("left", "center"):
                conflict("typography/align-unsupported", f"Alignment {value!r} must be left or center.")
            else:
                values["typography"]["align"] = value

    # Colour edits
    colour_edits = edits.get("colour") if isinstance(edits.get("colour"), dict) else {}
    for key, value in colour_edits.items():
        if key == "main":
            if not isinstance(value, str) or not MAIN_RE.match(value):
                conflict("colour/main-invalid", "colour.main must be a 6-digit hex colour, e.g. #2563EB.")
            else:
                values["colour"]["main"] = value.upper()
        elif key == "mode":
            if value not in ("system", "light", "dark"):
                conflict("colour/mode-unsupported", "colour.mode must be system, light or dark.")
            else:
                values["colour"]["mode"] = value
        elif key == "field":
            if value not in FIELDS:
                conflict("colour/field-unsupported", f"colour.field must be one of: {', '.join(FIELDS)}.")
            else:
                values["colour"]["field"] = value
        elif key == "accentWeight":
            if value not in ACCENT_WEIGHTS:
                conflict("colour/accent-unsupported", f"colour.accentWeight must be one of: {', '.join(ACCENT_WEIGHTS)}.")
            else:
                values["colour"]["accentWeight"] = value
        elif key == "tonal":
            if not isinstance(value, bool):
                conflict("colour/tonal-invalid", "colour.tonal must be true or false.")
            else:
                values["colour"]["tonal"] = value

    # Art edits and rendering resolution
    art = values.get("art") if isinstance(values.get("art"), dict) else {"mode": "none"}
    art_edits = edits.get("art") if isinstance(edits.get("art"), dict) else {}
    for key in ("mode", "scene", "layout", "asset", "prompt", "focal", "alt", "fallback"):
        if key in art_edits:
            art[key] = art_edits[key]
    art_mode = art.get("mode", "none")
    if art_mode not in ART_MODES:
        conflict("art/mode-unsupported", f"art.mode must be one of: {', '.join(sorted(ART_MODES))}.")
        art_mode = "none"
    scene = art.get("scene") if art.get("scene") in SCENES else detect_scene(design.get("brief") or {})
    prompt = str(art.get("prompt") or "").strip()
    asset = str(art.get("asset") or "").strip()
    focal = art.get("focal") or "50% 50%"
    if not isinstance(focal, str) or not FOCAL_RE.match(focal):
        conflict("art/focal-invalid", "art.focal must look like '50% 40%'.")
        focal = "50% 50%"
    alt = str(art.get("alt") or "").strip()
    fallback = art.get("fallback") if art.get("fallback") in ("", "scene") else ""
    if art.get("layout") not in (None, "") and art.get("layout") not in ART_LAYOUTS:
        conflict("art/layout-invalid", f"art.layout must be one of: {', '.join(sorted(ART_LAYOUTS))}.")
    if "layout" in art_edits and art_edits["layout"] not in ART_LAYOUTS:
        conflict("art/layout-invalid", f"art.layout must be one of: {', '.join(sorted(ART_LAYOUTS))}.")
    layout = art.get("layout") if art.get("layout") in ART_LAYOUTS else ""
    if not layout:
        if scene == "ridge":
            layout = "cover"
        elif (design.get("task") or {}).get("type") == "landing":
            layout = "footer"
        else:
            layout = "hero"
    if art_edits:
        if scene not in SCENES:
            conflict("art/scene-invalid", f"art.scene must be one of: {', '.join(sorted(SCENES))}.")
        if art.get("mode") == "scene" and "scene" in art_edits and art_edits["scene"] not in SCENES:
            conflict("art/scene-invalid", f"art.scene must be one of: {', '.join(sorted(SCENES))}.")

    art_render = {"mode": "none", "scene": scene, "layout": layout, "asset": "", "prompt": prompt, "focal": focal, "alt": alt}
    if art_mode == "scene":
        art_render["mode"] = "scene"
    elif art_mode == "image":
        if _asset_exists(base_dir, asset):
            art_render["mode"] = "image"
            art_render["asset"] = asset
        elif fallback == "scene" or art_edits.get("fallback") == "scene":
            art_render["mode"] = "scene"
        else:
            conflict("art/asset-missing", f"art asset not found: {asset or '(empty path)'} (relative to the design folder). Add the local image, set fallback to scene, or pick a scene backdrop.")
            art_render["mode"] = "scene"
    elif art_mode == "generate":
        if asset and _asset_exists(base_dir, asset):
            art_render["mode"] = "image"
            art_render["asset"] = asset
        elif prompt:
            art_render["mode"] = "scene"
            art_render["fallback_from_generate"] = True
        else:
            conflict("art/prompt-missing", "art.mode generate needs a prompt or an existing local asset.")
            art_render["mode"] = "scene"
    # Validate initial values too (for mutated design in tests)
    if art_mode == "scene" and art.get("scene") is not None and art.get("scene") not in SCENES:
        conflict("art/scene-invalid", f"art.scene must be one of: {', '.join(sorted(SCENES))}.")

    # Per-element style overrides (how the selected component should look)
    styles_edits = edits.get("styles")
    styles = {}
    if styles_edits is not None and not isinstance(styles_edits, dict):
        conflict("style/invalid", "edits.styles must be an object keyed by component.")
    elif isinstance(styles_edits, dict):
        for element, props in styles_edits.items():
            spec = STYLE_ELEMENTS.get(element)
            if not spec:
                conflict("style/element-unsupported", f"styles.{element} is not a selectable component.")
                continue
            if not isinstance(props, dict):
                conflict("style/element-invalid", f"styles.{element} must be an object of style properties.")
                continue
            clean = {}
            for prop, value in props.items():
                if prop not in spec:
                    conflict("style/prop-unsupported", f"styles.{element}.{prop} must be one of: {', '.join(spec)}.")
                    continue
                if not isinstance(value, str) or value not in spec[prop]:
                    conflict(
                        "style/value-unsupported",
                        f"styles.{element}.{prop} must be one of: {', '.join(spec[prop])}.",
                    )
                    continue
                clean[prop] = value
            if clean:
                styles[element] = clean

    # Density / motion / radius overrides
    if "density" in edits:
        if edits["density"] not in DENSITIES:
            conflict("density/unsupported", f"density must be one of: {', '.join(DENSITIES)}.")
        else:
            values["density"] = edits["density"]
    if "motion" in edits:
        if edits["motion"] not in MOTIONS:
            conflict("motion/unsupported", f"motion must be one of: {', '.join(MOTIONS)}.")
        else:
            values["motion"] = edits["motion"]
    radius = edits.get("radius", "soft")
    if radius not in RADII:
        conflict("radius/unsupported", f"radius must be one of: {', '.join(RADII)}.")
        radius = "soft"
    radius_px = RADII.get(radius, RADII["soft"])
    if "radius_px" in edits:
        raw_radius = edits["radius_px"]
        if isinstance(raw_radius, bool) or not isinstance(raw_radius, (int, float)) or not 0 <= raw_radius <= 32:
            conflict("radius/invalid", "radius_px must be a number from 0 to 32.")
        else:
            radius_px = int(round(raw_radius))
            radius = min(RADII, key=lambda key: abs(RADII[key] - radius_px)) if radius_px in RADII.values() else "custom"

    if values["composition"] == "artifact-stage" and values["artifact"] == "none":
        conflict("composition/needs-artifact", "Artifact-stage composition needs a phone or card artifact; choose an artifact source or another composition.")

    resolved = {
        "direction_id": base_id,
        "name": "Custom mix" if len(set(sources.values())) > 1 else str(base_dir_obj.get("name", "")),
        "sources": sources,
        "values": values,
        "main": values["colour"]["main"],
        "mode": values["colour"].get("mode", "system"),
        "tonal": bool(values["colour"].get("tonal", False)),
        "font": values["typography"]["font"],
        "radius": radius,
        "radius_px": radius_px,
        "styles": styles,
        "copy": values["copy"],
        "art_render": art_render,
        "edits": copy.deepcopy(edits),
    }
    return resolved, conflicts


def expand_task(design, resolved):
    task = copy.deepcopy(design.get("task") or infer_task(design.get("brief") or {}))
    brief = design.get("brief") or {}
    ttype = task.get("type", "landing")
    if not isinstance(task.get("screens"), list) or not task["screens"]:
        task["screens"] = [{"id": "home", "label": "Landing", "blocks": []}]
    if not isinstance(task.get("states"), list):
        task["states"] = []
    if ttype == "landing":
        sections = brief.get("sections") or []
        blocks = ["hero"] + (["facts"] if brief.get("facts") else []) + [s.get("type") for s in sections if s.get("type")] + ["footer"]
        task["screens"][0]["blocks"] = blocks
        task["sections"] = copy.deepcopy(sections)
    elif ttype in ("app", "component"):
        states = task.get("states") or []
        blocks = ["app-form", "states"] if states else ["app-form"]
        task["screens"][0]["blocks"] = blocks
        task["sections"] = copy.deepcopy(brief.get("sections") or [])
    for screen in task["screens"][1:]:
        if not isinstance(screen, dict):
            continue
        own_sections = screen.get("sections") if isinstance(screen.get("sections"), list) else []
        if not isinstance(screen.get("blocks"), list) or not screen.get("blocks"):
            screen["blocks"] = [s.get("type") for s in own_sections if isinstance(s, dict) and s.get("type")]
    return task


def apply_answers(design, answers, base_dir=None):
    if not isinstance(answers, dict):
        return None, None, [{"code": "answers/invalid", "message": "answers must be a JSON object"}]
    if "selection" in answers or "edits" in answers:
        selection = answers.get("selection") if isinstance(answers.get("selection"), dict) else {}
        edits = answers.get("edits") if isinstance(answers.get("edits"), dict) else {}
    else:
        selection = answers
        edits = {}
    resolved, conflicts = resolve_selection(design, selection, edits, base_dir=base_dir)
    task = expand_task(design, resolved)
    final = {
        "schema": SCHEMA_VERSION,
        "final": True,
        "brief": copy.deepcopy(design.get("brief") or {}),
        "task": task,
        "selection": selection,
        "edits": edits,
        "resolved": resolved,
        "conflicts": conflicts,
    }
    normalized = {
        "selection": {"base": resolved.get("direction_id"), "axes": resolved.get("sources", {})},
        "edits": copy.deepcopy(edits),
    }
    return final, normalized, conflicts


# --------------------------------------------------------------------------- rendering helpers

CHECK_ICON = '<path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
DOT_ICON = '<circle cx="12" cy="12" r="5" fill="currentColor"/>'
MARK_SHAPES = [
    '<path d="M19 5C11 5 6 9 6 16c0 1.4.3 2.6.8 3.7C9 14 12.8 11.2 17 9.8c-3.4 2.3-6.4 5.4-8.2 9.7 1 .4 2 .5 3.2.5 6 0 9-5.4 9-15z" fill="currentColor"/>',
    '<path d="M12 4c3.2 3.8 4.8 6.6 4.8 9.1A4.8 4.8 0 0 1 7.2 13C7.2 10.6 8.8 7.8 12 4z" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/><path d="M12 9.5v7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    '<path d="M5 12.5l4.5 4.5L19 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
    '<rect x="7" y="7" width="18" height="18" rx="2" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M12 16l3.2 3.2L23 12" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
]

FRAME_CSS = r"""
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--field-bg);color:var(--field-ink);font-family:var(--font-sans);font-size:16px;line-height:1.55;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
img,svg{display:block;max-width:100%}
h1,h2,h3,p,ul,ol,dl,dd,figure{margin:0}
ul,ol{margin:0;padding:0;list-style:none}
a{color:inherit}
button,input,select,textarea{font:inherit}
.skip{position:absolute;left:-9999px;top:8px;z-index:20;display:inline-flex;align-items:center;min-height:44px;padding:10px 14px;background:var(--surface);color:var(--text);border-radius:var(--radius);font-size:14px;font-weight:600;text-decoration:none}
.skip:focus{left:12px}
:focus-visible{outline:2px solid var(--field-focus,var(--main));outline-offset:3px}
.wrap{width:100%;max-width:1160px;margin-inline:auto;padding-inline:clamp(20px,4vw,48px)}
.field-bg{--field-bg:var(--bg);--field-ink:var(--text);--field-ink-muted:var(--text-muted);--field-border:var(--border);--field-border-strong:var(--border-strong);--action-bg:var(--main);--action-ink:var(--on-main);--field-focus:var(--main)}
.field-bg-subtle{--field-bg:var(--bg-subtle);--field-ink:var(--text);--field-ink-muted:var(--text-muted);--field-border:var(--border);--field-border-strong:var(--border-strong);--action-bg:var(--main);--action-ink:var(--on-main);--field-focus:var(--main)}
.field-surface{--field-bg:var(--surface);--field-ink:var(--text);--field-ink-muted:var(--text-muted);--field-border:var(--border);--field-border-strong:var(--border-strong);--action-bg:var(--main);--action-ink:var(--on-main);--field-focus:var(--main)}
.field-tone-light{--field-bg:var(--tone-light);--field-ink:var(--tone-dark);--field-ink-muted:color-mix(in srgb,var(--tone-dark) 84%,var(--tone-light));--field-border:color-mix(in srgb,var(--tone-dark) 18%,var(--tone-light));--field-border-strong:color-mix(in srgb,var(--tone-dark) 38%,var(--tone-light));--action-bg:var(--tone-dark);--action-ink:var(--tone-light);--field-focus:var(--tone-dark)}
.field-tone-dark{--field-bg:var(--tone-dark);--field-ink:var(--tone-light);--field-ink-muted:color-mix(in srgb,var(--tone-light) 84%,var(--tone-dark));--field-border:color-mix(in srgb,var(--tone-light) 22%,var(--tone-dark));--field-border-strong:color-mix(in srgb,var(--tone-light) 42%,var(--tone-dark));--action-bg:var(--tone-light);--action-ink:var(--tone-dark);--field-focus:var(--tone-light)}
.field-main{--field-bg:var(--main);--field-ink:var(--on-main);--field-ink-muted:color-mix(in srgb,var(--on-main) 86%,var(--main));--field-border:color-mix(in srgb,var(--on-main) 22%,var(--main));--field-border-strong:color-mix(in srgb,var(--on-main) 44%,var(--main));--action-bg:var(--on-main);--action-ink:var(--main);--field-focus:var(--on-main)}
.topbar{padding-block:10px}
.nav-row{display:flex;align-items:center;justify-content:space-between;gap:12px 20px;flex-wrap:wrap}
.brand{display:inline-flex;align-items:center;gap:10px;font-size:16px;font-weight:600;line-height:1.1;letter-spacing:-.01em}
.brand-mark{width:32px;height:32px;flex:none;display:grid;place-items:center;padding:0;line-height:1;background:var(--main);color:var(--on-main);border-radius:var(--radius)}
.brand-mark svg{width:18px;height:18px;max-width:18px}
.brand-mark .logo{width:32px;height:32px;max-width:32px}
.nav{display:flex;align-items:center;justify-content:flex-end;gap:2px;flex-wrap:wrap}
.nav a{display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:44px;padding:0 10px;font-size:14px;font-weight:500;line-height:1.2;color:var(--field-ink-muted);text-decoration:none}
.nav a:hover{color:var(--field-ink);text-decoration:underline;text-underline-offset:4px}
.hero{padding-block:clamp(24px,3.8vw,44px) clamp(26px,3.8vw,44px)}
.hero-grid{display:grid;gap:clamp(28px,5vw,56px);align-items:center}
.hero--split-editorial .hero-grid,.hero--committed-field .hero-grid{grid-template-columns:minmax(0,1.02fr) minmax(0,.98fr)}
.hero--artifact-stage .hero-grid{grid-template-columns:minmax(0,.84fr) minmax(0,1.16fr)}
.hero--ledger-split .hero-grid{grid-template-columns:minmax(0,.92fr) minmax(0,1.08fr)}
.hero--centered-stage .hero-grid{grid-template-columns:minmax(0,1fr);gap:28px;text-align:center}
.hero--centered-stage .hero-copy{max-width:820px;margin-inline:auto}
.hero--centered-stage .acts{justify-content:center}
.hero--centered-stage .lead{margin-inline:auto;max-width:50ch}
.hero--centered-stage .diff{margin-inline:auto}
.hero--centered-stage .proof-list{margin-inline:auto;text-align:left;grid-template-columns:repeat(3,minmax(0,1fr));max-width:760px}
.hero-copy{min-width:0}
h1{text-wrap:balance}
.typo-editorial h1{font-size:calc(clamp(42px,5.5vw,70px)*var(--el-h1-scale,1));line-height:var(--el-h1-line,1.02);letter-spacing:var(--el-h1-tracking,-.03em);font-weight:var(--el-h1-weight,500);max-width:12ch}
.typo-open h1{font-size:calc(clamp(40px,5vw,64px)*var(--el-h1-scale,1));line-height:var(--el-h1-line,1.06);letter-spacing:var(--el-h1-tracking,-.02em);font-weight:var(--el-h1-weight,600);max-width:14ch}
.typo-grotesk h1{font-size:calc(clamp(44px,5.4vw,72px)*var(--el-h1-scale,1));line-height:var(--el-h1-line,1);letter-spacing:var(--el-h1-tracking,-.03em);font-weight:var(--el-h1-weight,600);max-width:13ch}
.typo-compact h1{font-size:calc(clamp(36px,4.3vw,56px)*var(--el-h1-scale,1));line-height:var(--el-h1-line,1.06);letter-spacing:var(--el-h1-tracking,-.025em);font-weight:var(--el-h1-weight,600);max-width:14ch}
.typo-align-center h1,.typo-align-center .lead{margin-inline:auto}
.lead{margin-top:18px;max-width:46ch;font-size:calc(clamp(17px,1.45vw,20px)*var(--el-lead-scale,1));line-height:var(--el-lead-line,1.55);font-weight:var(--el-lead-weight,400);color:var(--field-ink-muted);text-wrap:pretty}
.diff{display:flex;align-items:flex-start;gap:8px;max-width:46ch;margin-top:16px;font-size:14px;line-height:1.5;color:var(--field-ink)}
.diff-ic{width:18px;height:18px;flex:none;margin-top:2px;color:var(--field-ink)}
.acts{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-top:24px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;min-width:44px;padding:0 22px;border:1px solid transparent;border-radius:var(--radius);font:inherit;font-size:15px;font-weight:600;line-height:1.2;text-align:center;text-decoration:none;cursor:pointer}
.btn-primary{background:var(--action-bg,var(--main));color:var(--action-ink,var(--on-main));border:1px solid transparent;border-width:var(--el-primary-border-w,1px);border-style:solid;border-color:transparent;border-radius:var(--el-primary-radius,var(--radius));font-weight:var(--el-primary-weight,600)}
.btn-primary:hover{text-decoration:underline;text-underline-offset:4px}
.btn-quiet{background:transparent;color:var(--field-ink);border:1px solid transparent;border-width:var(--el-secondary-border-w,1px);border-style:solid;border-color:transparent;border-radius:var(--el-secondary-radius,var(--radius));padding-inline:4px;min-height:44px;text-decoration:underline;text-underline-offset:4px;text-decoration-color:var(--field-border-strong);font-weight:var(--el-secondary-weight,600)}
.btn-quiet:hover{text-decoration-color:var(--field-ink)}
.proof-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 18px;margin-top:20px;max-width:58ch}
.proof-list li{display:grid;grid-template-columns:18px minmax(0,1fr);gap:8px;align-items:start;font-size:14px;line-height:1.45;color:var(--field-ink-muted)}
.proof-ic{width:18px;height:18px;display:grid;place-items:center;padding:0;line-height:1;color:var(--field-ink);margin-top:1px}
.proof-ic svg{width:16px;height:16px}
.proof-fact{display:block;text-wrap:pretty}
.media-stage{position:relative;min-height:clamp(320px,40vw,440px);display:flex;align-items:center;justify-content:center;isolation:isolate;overflow:hidden;width:100%;min-width:0}
.media-stage::before{content:"";position:absolute;z-index:-2;right:6%;bottom:8%;width:44%;height:56%;background:color-mix(in srgb,var(--accent) 16%,var(--field-bg));border-radius:0}
.accent-visible .media-stage::before{background:var(--accent);opacity:.28;width:58%;height:70%;right:4%;bottom:10%}
.accent-strong .media-stage::before{background:var(--accent);opacity:.78;width:66%;height:76%;right:2%;bottom:8%}
.art{position:absolute;inset:0;z-index:-1;overflow:hidden;background:var(--accent-subtle)}
.art-svg{width:100%;height:100%;display:block}
.art-img{width:100%;height:100%;object-fit:cover}
.hero--art-cover{position:relative;isolation:isolate;overflow:hidden;min-height:clamp(540px,78vh,780px);display:flex;align-items:center}
.hero--art-cover::before{content:"";position:absolute;inset:0;z-index:1;background:color-mix(in srgb,var(--tone-dark) 62%,transparent)}
.hero--art-cover .art{position:absolute;inset:0;z-index:0;background:var(--tone-dark)}
.hero--art-cover .wrap{position:relative;z-index:2}
.hero--art-cover .hero-copy{--field-ink:var(--tone-light);--field-ink-muted:color-mix(in srgb,var(--tone-light) 84%,var(--tone-dark));color:var(--field-ink)}
.hero--art-cover h1{color:var(--field-ink)}
.hero--art-cover .lead,.hero--art-cover .diff{color:var(--field-ink-muted)}
.hero--art-cover .diff-ic{color:var(--field-ink)}
.hero--art-cover .proof-list li{color:var(--field-ink-muted)}
.hero--art-cover .btn-quiet{color:var(--field-ink);text-decoration-color:color-mix(in srgb,var(--tone-light) 40%,transparent)}
.hero--art-cover .media-stage::before{display:none}
.el-headline-tone-ink h1{color:var(--field-ink)}
.el-headline-tone-muted h1{color:var(--field-ink-muted)}
.el-headline-tone-main h1{color:var(--main)}
.el-lead-tone-ink .lead{color:var(--field-ink)}
.el-lead-tone-main .lead{color:var(--main)}
.el-primary-tone-ink .btn-primary{background:var(--field-ink);color:var(--field-bg);border-color:var(--field-border-strong)}
.el-primary-tone-outline .btn-primary{background:transparent;color:var(--field-ink);border-color:var(--field-border-strong)}
.el-secondary-tone-outline .btn-quiet{background:transparent;color:var(--field-ink);border-color:var(--field-border-strong);text-decoration:none;padding-inline:18px}
.el-secondary-tone-solid .btn-quiet{background:var(--field-ink);color:var(--field-bg);border-color:transparent;text-decoration:none;padding-inline:18px}
.el-primary-bg-main .btn-primary{background:var(--main);color:var(--on-main)}
.el-primary-bg-ink .btn-primary{background:var(--field-ink);color:var(--field-bg)}
.el-primary-bg-surface .btn-primary{background:var(--surface);color:var(--text)}
.el-primary-bg-tint .btn-primary{background:var(--tone-light);color:var(--tone-dark)}
.el-primary-bg-transparent .btn-primary{background:transparent}
.el-secondary-bg-main .btn-quiet{background:var(--main);color:var(--on-main)}
.el-secondary-bg-ink .btn-quiet{background:var(--field-ink);color:var(--field-bg)}
.el-secondary-bg-surface .btn-quiet{background:var(--surface);color:var(--text)}
.el-secondary-bg-tint .btn-quiet{background:var(--tone-light);color:var(--tone-dark)}
.el-secondary-bg-transparent .btn-quiet{background:transparent}
.el-primary-border-main .btn-primary{border-color:var(--main)}
.el-primary-border-ink .btn-primary{border-color:var(--field-ink)}
.el-primary-border-muted .btn-primary{border-color:var(--field-border-strong)}
.el-primary-border-inverse .btn-primary{border-color:var(--action-ink,var(--on-main))}
.el-primary-border-surface .btn-primary{border-color:var(--surface)}
.el-secondary-border-main .btn-quiet{border-color:var(--main)}
.el-secondary-border-ink .btn-quiet{border-color:var(--field-ink)}
.el-secondary-border-muted .btn-quiet{border-color:var(--field-border-strong)}
.el-secondary-border-inverse .btn-quiet{border-color:var(--field-bg)}
.el-secondary-border-surface .btn-quiet{border-color:var(--surface)}
.el-artifact-bg-surface .artifact{background:var(--surface);color:var(--text)}
.el-artifact-bg-bg .artifact{background:var(--bg);color:var(--text)}
.el-artifact-bg-bg-subtle .artifact{background:var(--bg-subtle);color:var(--text)}
.el-artifact-bg-transparent .artifact{background:transparent}
.el-artifact-border-main .artifact{border-color:var(--main)}
.el-artifact-border-ink .artifact{border-color:var(--field-ink)}
.el-artifact-border-muted .artifact{border-color:var(--field-border-strong)}
.el-artifact-border-inverse .artifact{border-color:var(--field-bg)}
.foot--art{background:var(--main);color:var(--on-main);border-top:0;padding-bottom:0}
.foot--art .foot-row{padding-block:clamp(28px,4vw,44px) clamp(22px,3vw,32px)}
.foot--art .brand-mark{background:var(--on-main);color:var(--main)}
.foot--art p,.foot--art .foot-links a{color:color-mix(in srgb,var(--on-main) 86%,var(--main))}
.foot--art .foot-links a:hover{color:var(--on-main)}
.foot-art{position:relative;width:100%;background:var(--tone-light)}
.foot-art .art--footer{position:relative;inset:auto;z-index:auto;width:100%;height:clamp(240px,32vw,430px);background:var(--tone-light)}
.foot-art .art-svg{display:block;width:100%;height:100%}
.foot-art .art-img{display:block}
.stage-stack{position:relative;z-index:1;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:16px;width:100%;padding:16px;min-width:0}
.artifact{position:relative;z-index:1;width:min(calc(100% - 0px),340px);max-width:100%;background:var(--surface);color:var(--text);border-style:solid;border-width:var(--el-card-border-w,1px);border-color:var(--border-strong);border-radius:var(--el-card-radius,var(--radius));padding:var(--el-card-pad,20px);display:grid;gap:14px}
.artifact-head{display:flex;align-items:center;gap:10px}
.artifact-mark{width:32px;height:32px;flex:none;display:grid;place-items:center;padding:0;line-height:1;background:var(--main);color:var(--on-main);border-radius:var(--radius)}
.artifact-mark svg{width:18px;height:18px;max-width:18px}
.artifact-title{font-size:16px;font-weight:600;line-height:1.2;letter-spacing:-.01em}
.artifact-meta{margin-top:2px;font-size:12px;line-height:1.35;color:var(--text-muted)}
.artifact-fields{display:grid;gap:10px}
.field{display:grid;gap:4px}
.field label{font-size:12px;line-height:1.3;font-weight:600;color:var(--text-muted)}
.field input{width:100%;min-height:44px;padding:10px 12px;border:1px solid var(--border-strong);border-radius:var(--radius);background:var(--bg);color:var(--text);font-size:14px;line-height:1.2}
.field input:focus{border-color:var(--main)}
.artifact-lines{display:grid;gap:0}
.artifact-lines li{padding:10px 0;border-top:1px solid var(--border);font-size:14px;line-height:1.4;color:var(--text)}
.artifact-actions{display:flex;flex-wrap:wrap;align-items:center;gap:8px}
.artifact .btn{min-height:44px;padding:0 16px;font-size:14px}
.artifact .btn-primary{background:var(--main);color:var(--on-main)}
.artifact .btn-primary:hover{background:var(--main-hover);color:var(--on-main);text-decoration:none}
.artifact .btn-quiet{color:var(--text);text-decoration-color:var(--border-strong)}
.artifact-note{font-size:12px;line-height:1.45;color:var(--text-muted)}
.artifact-proof{display:grid;gap:0}
.artifact-proof li{display:grid;grid-template-columns:18px minmax(0,1fr);gap:8px;padding:12px 0;border-top:1px solid var(--border);font-size:14px;line-height:1.45;color:var(--text)}
.ledger{width:min(100%,420px);padding:16px 0;display:grid}
.ledger li{display:grid;grid-template-columns:18px minmax(0,1fr);gap:8px;padding:12px 0;border-top:1px solid var(--field-border)}
.ledger .proof-fact{font-size:14px;color:var(--field-ink)}
.secondary{padding-block:clamp(24px,3.6vw,42px);border-top:1px solid var(--field-border)}
.sec-head{max-width:65ch}
.screen-head{padding-block:22px 0}
.sec-title{font-size:clamp(26px,3vw,36px);line-height:1.16;letter-spacing:-.02em;font-weight:600;text-wrap:balance}
.sec-lead{margin-top:12px;font-size:17px;line-height:1.6;color:var(--field-ink-muted);max-width:60ch;text-wrap:pretty}
.row-list{display:grid;margin-top:20px;max-width:980px}
.row{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:24px;padding:16px 0;border-top:1px solid var(--field-border)}
.row h3{font-size:17px;font-weight:600;line-height:1.3;letter-spacing:-.01em}
.row p{font-size:15px;line-height:1.55;color:var(--field-ink-muted);max-width:62ch;text-wrap:pretty}
.bullet-list{display:grid;gap:8px;margin-top:18px;max-width:60ch}
.bullet-list li{display:grid;grid-template-columns:18px minmax(0,1fr);gap:8px;align-items:start;font-size:15px;line-height:1.5;color:var(--field-ink)}
.price-list{display:grid;margin-top:20px;max-width:880px}
.price-row{display:grid;grid-template-columns:minmax(0,.7fr) minmax(0,1.3fr);gap:24px;padding:18px 0;border-top:1px solid var(--field-border)}
.price-name{font-size:17px;font-weight:600;line-height:1.3}
.price-value{font-size:30px;font-weight:600;line-height:1.1;letter-spacing:-.02em;margin-top:8px}
.price-detail{font-size:15px;line-height:1.55;color:var(--field-ink-muted);margin-bottom:8px;max-width:58ch}
.price-features{display:grid;gap:6px;margin-top:8px}
.price-features li{display:grid;grid-template-columns:16px minmax(0,1fr);gap:8px;font-size:14px;line-height:1.45;color:var(--field-ink)}
.price-features svg{width:16px;height:16px;color:var(--field-ink);margin-top:2px}
.faq-list{display:grid;margin-top:20px;max-width:800px}
.faq-item{border-top:1px solid var(--field-border);padding:4px 0}
.faq-item summary{display:flex;align-items:center;min-height:44px;cursor:pointer;font-size:16px;font-weight:600;line-height:1.4;list-style:none}
.faq-item summary::-webkit-details-marker{display:none}
.faq-item p{padding:6px 0 14px;font-size:15px;line-height:1.55;color:var(--field-ink-muted);max-width:62ch}
.sec-cta .btn{margin-top:18px}
.state-list{display:grid;margin-top:20px;max-width:980px}
.state-row{padding:18px 0;border-top:1px solid var(--field-border);display:grid;gap:8px;max-width:65ch;justify-items:start}
.chip{display:inline-flex;align-items:center;min-height:28px;padding:0 10px;border-radius:var(--radius);background:var(--surface-active);color:var(--text);font-size:12px;font-weight:600;line-height:1.2}
.state-title{font-size:20px;font-weight:600;line-height:1.25;letter-spacing:-.01em}
.state-body{font-size:15px;line-height:1.55;color:var(--field-ink-muted);max-width:60ch}
.state-row .btn-quiet{font-size:14px}
.foot{padding-block:26px 36px;border-top:1px solid var(--field-border)}
.foot-row{display:flex;justify-content:space-between;align-items:flex-start;gap:20px;flex-wrap:wrap}
.foot .brand{padding-top:2px}
.foot p{margin-top:8px;max-width:44ch;font-size:14px;line-height:1.5;color:var(--field-ink-muted)}
.foot-links{display:flex;gap:4px 8px;flex-wrap:wrap}
.foot-links a{display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:44px;padding:0 8px;font-size:14px;line-height:1.2;color:var(--field-ink-muted);text-decoration:none}
.foot-links a:hover{color:var(--field-ink);text-decoration:underline;text-underline-offset:4px}
.density-compact .hero{padding-block:24px 30px}
.density-compact .media-stage{min-height:clamp(300px,36vw,390px)}
.density-compact .secondary{padding-block:24px 30px}
.density-airy .hero{padding-block:clamp(36px,5vw,64px) clamp(36px,5vw,56px)}
.density-airy .row,.density-airy .price-row{padding:20px 0}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@media (prefers-reduced-motion: no-preference){
  .motion-rise .hero-copy{animation:rise .5s cubic-bezier(.2,.7,.2,1) both}
  .motion-fade .media-stage{animation:fade .55s cubic-bezier(.2,.7,.2,1) both}
}
@media (prefers-reduced-motion: reduce){
  *,*::before,*::after{animation:none!important;transition:none!important;scroll-behavior:auto!important}
}
@media (max-width:760px){
  .wrap{padding-inline:20px}
  .topbar{padding-block:8px}
  .nav{justify-content:flex-start}
  .hero{padding-block:20px 28px}
  .hero .hero-grid{grid-template-columns:minmax(0,1fr);gap:24px}
  .hero--centered-stage .hero-grid{text-align:left}
  .hero--centered-stage .hero-grid .acts{justify-content:flex-start}
  .hero--centered-stage .hero-grid h1,.hero--centered-stage .hero-grid .lead,.hero--centered-stage .hero-grid .diff{margin-inline:0}
  .hero--centered-stage .proof-list{margin-inline:0;grid-template-columns:repeat(2,minmax(0,1fr))}
  .proof-list{max-width:52ch}
  h1{max-width:14ch}
  .typo-editorial h1{font-size:calc(clamp(36px,10.6vw,48px)*var(--el-h1-scale,1))}
  .typo-open h1,.typo-grotesk h1{font-size:calc(clamp(34px,10vw,46px)*var(--el-h1-scale,1))}
  .typo-compact h1{font-size:calc(clamp(32px,9.4vw,42px)*var(--el-h1-scale,1))}
  .lead{font-size:calc(17px*var(--el-lead-scale,1));max-width:44ch}
  .media-stage{min-height:300px}
  .artifact{width:min(100%,340px);padding:var(--el-card-pad,16px)}
  .stage-stack{padding:12px;gap:12px}
  .row,.price-row{grid-template-columns:minmax(0,1fr);gap:8px}
  .secondary{padding-block:24px 30px}
  .sec-title{font-size:26px}
  .foot{padding-block:24px 32px}
  .foot-row{flex-direction:column}
}
"""


def sanitize_logo(logo):
    if not logo:
        return ""
    svg = logo.strip()
    match = re.match(r"<svg\b([^>]*)>", svg, re.S | re.I)
    if not match:
        return ""
    attrs = match.group(1)
    extras = []
    if not re.search(r"\bclass\s*=", attrs, re.I):
        extras.append(' class="logo"')
    else:
        attrs = re.sub(
            r"\bclass\s*=\s*([\"'])(.*?)\1",
            lambda cm: f'class="logo {cm.group(2)}"',
            attrs, count=1, flags=re.S | re.I,
        )
    if not re.search(r"\baria-hidden\s*=", attrs, re.I) and not re.search(r"\brole\s*=", attrs, re.I):
        extras.append(' aria-hidden="true"')
    svg = svg[:match.start(1)] + attrs + "".join(extras) + svg[match.end(1):]

    def repl(cm):
        h = cm.group(0).lower()
        if h in ("#fff", "#ffffff"):
            return "var(--logo-on, var(--on-main))"
        return "var(--logo-ink, var(--main))"

    return re.sub(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", repl, svg)


def brand_mark_html(brief, idx=0):
    if brief.get("logo"):
        return sanitize_logo(brief["logo"])
    return (
        '<span class="brand-mark" aria-hidden="true"><svg viewBox="0 0 32 32" focusable="false">'
        + MARK_SHAPES[idx % len(MARK_SHAPES)] + "</svg></span>"
    )


def favicon_data_uri(main, idx=0):
    mark = MARK_SHAPES[idx % len(MARK_SHAPES)]
    raw = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        f'<rect width="32" height="32" rx="8" fill="{esc(main)}"/>{mark}</svg>'
    )
    return "data:image/svg+xml," + quote(raw, safe="")


def font_link(font):
    if not font or font not in FONT_FAMILIES:
        return ""
    q = FONT_FAMILIES[font]
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        f'<link href="https://fonts.googleapis.com/css2?family={q}&amp;display=swap" rel="stylesheet">\n'
    )


def element_style_css(styles):
    """CSS variables for per-element style overrides selected on the canvas."""
    styles = styles if isinstance(styles, dict) else {}
    out = []
    for element, props in styles.items():
        if not isinstance(props, dict):
            continue
        for prop, value in props.items():
            var_name = STYLE_VAR_MAP.get(element, {}).get(prop)
            if not var_name:
                continue
            mapped = STYLE_ELEMENTS.get(element, {}).get(prop, {}).get(value)
            if mapped is None:
                continue
            text = f"{mapped:g}" if isinstance(mapped, (int, float)) else str(mapped)
            out.append(f"{var_name}:{text}")
    return ":root{" + ";".join(out) + "}" if out else ""


def style_body_classes(styles):
    styles = styles if isinstance(styles, dict) else {}
    classes = []
    for element, props in STYLE_CLASS_MAP.items():
        chosen = styles.get(element) or {}
        for prop, prefix in props.items():
            value = chosen.get(prop)
            if value:
                classes.append(f"el-{element}-{prefix}-{value}")
    return classes


def token_css(resolved):
    pal = build_palette(resolved["main"], tonal=resolved.get("tonal", False))
    font = resolved["font"]
    fam = f'"{font}",ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif'
    style_css = element_style_css(resolved.get("styles") or {})
    return palette_css(pal) + (
        f"\n:root{{color-scheme:light dark;--font-sans:{fam};--font-display:{fam};--radius:{int(resolved['radius_px'])}px;--ease:cubic-bezier(.2,.7,.2,1)}}\n"
        + (style_css + "\n" if style_css else "")
    )


def icon_html(path, cls="proof-ic"):
    return f'<span class="{cls}" aria-hidden="true"><svg viewBox="0 0 24 24" focusable="false">{path}</svg></span>'


def proof_list_html(facts, cls="proof-list"):
    if not facts:
        return ""
    items = []
    for idx, fact in enumerate(facts):
        source = str(fact.get("source", "")).strip()
        where = str(fact.get("where", "")).strip()
        attrs = f' data-source="{esc(source)}"' if source else ""
        if where:
            attrs += f' data-where="{esc(where)}"'
        items.append(
            f"<li{attrs}>{icon_html(CHECK_ICON if idx % 2 == 0 else DOT_ICON)}"
            f'<span class="proof-fact">{esc(fact.get("fact", ""))}</span></li>'
        )
    return f'<ul class="{cls}">' + "".join(items) + "</ul>"


def _svg_stars(rng, count, y_max, fill="var(--tone-light)"):
    items = []
    for _ in range(count):
        x = rng.uniform(0, 1440)
        y = rng.uniform(0, y_max)
        r = round(rng.uniform(0.6, 1.7), 2)
        op = round(rng.uniform(0.32, 0.92), 2)
        items.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" opacity="{op}"/>')
    return "".join(items)


def _svg_sparkle(x, y, size, fill="var(--tone-light)", opacity=".85"):
    return (
        f'<path d="M{x} {y - size}l{size * .24:.1f} {size * .76:.1f}L{x + size} {y}l{-size * .76:.1f} {size * .24:.1f}'
        f'L{x} {y + size}l{-size * .24:.1f} {-size * .76:.1f}L{x - size} {y}l{size * .76:.1f} {-size * .24:.1f}Z" '
        f'fill="{fill}" opacity="{opacity}"/>'
    )


def _svg_birds(rng, count, x0, x1, y0, y1, fill, opacity=".8", size=1.0):
    items = []
    for _ in range(count):
        x = rng.uniform(x0, x1)
        y = rng.uniform(y0, y1)
        s = size * rng.uniform(0.65, 1.25)
        items.append(
            f'<path d="M{x - 8 * s:.1f} {y:.1f}Q{x - 4 * s:.1f} {y - 5 * s:.1f} {x:.1f} {y:.1f}'
            f'Q{x + 4 * s:.1f} {y - 5 * s:.1f} {x + 8 * s:.1f} {y:.1f}" '
            f'fill="none" stroke="{fill}" stroke-width="{1.5 * s:.2f}" stroke-linecap="round" opacity="{opacity}"/>'
        )
    return "".join(items)


def _svg_pine(x, base, height, fill, opacity=1.0):
    top = base - height
    width = height * 0.36
    parts = [f'<g fill="{fill}" opacity="{opacity:g}">']
    for i in range(4):
        y0 = top + height * 0.14 * i
        y1 = y0 + height * 0.34
        w = width * (0.35 + 0.18 * i)
        cx = x + (height * 0.012) * (1 if i % 2 else -1)
        parts.append(f'<path d="M{cx:.1f} {y0:.1f}L{cx + w:.1f} {y1:.1f}L{cx - w:.1f} {y1:.1f}Z"/>')
    parts.append(f'<rect x="{x - height * .022:.1f}" y="{base - height * .13:.1f}" width="{height * .044:.1f}" height="{height * .15:.1f}"/>')
    parts.append("</g>")
    return "".join(parts)


def _svg_pine_row(rng, ranges, fill, opacity=.9):
    items = []
    for x0, x1, base, hmin, hmax, count in ranges:
        for i in range(count):
            x = x0 + (x1 - x0) * (i + rng.uniform(0.05, 0.95)) / max(1, count)
            base_y = base + rng.uniform(-10, 10)
            h = rng.uniform(hmin, hmax)
            items.append(_svg_pine(x, base_y, h, fill, opacity * rng.uniform(0.72, 1)))
    return "".join(items)


def _svg_grass(rng, ranges, fill, opacity=".75"):
    items = []
    for x0, x1, base_y, count, hmin, hmax in ranges:
        for _ in range(count):
            x = rng.uniform(x0, x1)
            y = base_y + rng.uniform(-8, 8)
            blades = rng.randint(3, 5)
            for b in range(blades):
                bx = x + (b - blades / 2) * rng.uniform(2.2, 4.0)
                h = rng.uniform(hmin, hmax)
                lean = rng.uniform(-0.28, 0.32) * h
                items.append(
                    f'<path d="M{bx:.1f} {y:.1f}Q{bx + lean * .35:.1f} {y - h * .55:.1f} {bx + lean:.1f} {y - h:.1f}" '
                    f'fill="none" stroke="{fill}" stroke-width="{rng.uniform(1.0, 1.8):.2f}" stroke-linecap="round" opacity="{opacity}"/>'
                )
    return "".join(items)


def _svg_rider(x, base, scale, fill, opacity=1.0):
    return (
        f'<g transform="translate({x} {base}) scale({scale})" fill="{fill}" opacity="{opacity:g}">'
        '<path d="M-82 -108C-86 -128 -64 -142 -28 -142C8 -142 40 -134 62 -124C82 -114 90 -98 82 -84'
        'C72 -70 38 -64 0 -66C-40 -68 -72 -78 -82 -92Z"/>'
        '<path d="M48 -118C62 -142 84 -172 104 -186C112 -191 120 -186 118 -178L138 -162C144 -156 140 -148 132 -150'
        'L116 -154C104 -140 94 -126 88 -104C74 -102 58 -108 50 -114Z"/>'
        '<path d="M96 -188L101 -204L111 -188Z"/>'
        '<path d="M100 -190C112 -184 124 -172 130 -158C120 -166 110 -174 100 -178Z"/>'
        '<path d="M-78 -122C-108 -126 -132 -110 -148 -94C-124 -98 -106 -102 -92 -98C-82 -94 -76 -108 -78 -122Z"/>'
        '<path d="M46 -82C58 -58 66 -40 76 -26C84 -16 92 -8 96 -2L88 4C80 -6 70 -16 62 -28C52 -42 44 -58 36 -74Z"/>'
        '<path d="M30 -80C38 -58 32 -38 18 -22C10 -12 4 -4 0 4L10 8C18 -2 26 -12 34 -24C46 -42 48 -62 44 -78Z"/>'
        '<path d="M-44 -78C-54 -54 -66 -36 -80 -22C-88 -14 -96 -6 -102 0L-92 6C-84 -4 -74 -14 -64 -26C-52 -42 -40 -60 -32 -78Z"/>'
        '<path d="M-26 -80C-36 -56 -48 -36 -64 -20C-72 -12 -80 -4 -86 4L-76 10C-68 0 -58 -10 -48 -20C-34 -36 -20 -58 -14 -78Z"/>'
        '<path d="M-12 -164C-8 -184 14 -188 24 -170L32 -130L-18 -126Z"/>'
        '<path d="M-2 -130C12 -134 28 -128 34 -114L22 -96L4 -100L-4 -116Z"/>'
        '<circle cx="12" cy="-190" r="10"/>'
        '<path d="M-4 -193C0 -210 24 -212 32 -196L28 -184C18 -192 6 -194 -4 -193Z"/>'
        '<path d="M18 -162L62 -124L54 -116L8 -154Z"/>'
        '<path d="M54 -116L122 -154" fill="none" stroke="' + fill + '" stroke-width="2.2" stroke-linecap="round"/>'
        '</g>'
    )


def _svg_hiker(x, base, scale, fill, opacity=1.0):
    return (
        f'<g transform="translate({x} {base}) scale({scale})" fill="{fill}" opacity="{opacity:g}">'
        '<circle cx="1" cy="-58" r="6.4"/>'
        '<path d="M-7 -50C1 -55 12 -53 16 -45L18 -25L9 -16L8 -8L-8 -8L-10 -20L-16 -28L-14 -42Z"/>'
        '<path d="M-16 -50C-25 -43 -26 -28 -20 -19L-10 -26L-9 -42Z"/>'
        '<path d="M-8 -8L-15 10H-7L0 -3ZM5 -8L12 10H20L13 -10Z"/>'
        f'<path d="M13 -42L31 -14" fill="none" stroke="{fill}" stroke-width="2.6" stroke-linecap="round"/>'
        '</g>'
    )


def _svg_penguin(x, base, scale, dark="var(--tone-dark)", light="var(--tone-light)"):
    return (
        f'<g transform="translate({x} {base}) scale({scale})">'
        '<ellipse cx="2" cy="3" rx="34" ry="11" fill="var(--main)" opacity=".22"/>'
        f'<path d="M0 -90C-20 -90 -37 -64 -37 -30C-37 4 -24 22 0 22C24 22 37 4 37 -30C37 -64 20 -90 0 -90Z" fill="{dark}"/>'
        f'<path d="M-2 -72C-15 -68 -23 -48 -23 -22C-23 0 -14 15 -2 19C7 11 13 -5 13 -24C13 -48 7 -68 -2 -72Z" fill="{light}"/>'
        f'<path d="M-35 -48C-51 -43 -58 -24 -52 -6C-44 -12 -38 -24 -36 -36Z" fill="{dark}"/>'
        f'<path d="M35 -50C49 -43 55 -24 50 -6C43 -12 38 -24 36 -36Z" fill="{dark}"/>'
        f'<circle cx="-2" cy="-74" r="16" fill="{dark}"/>'
        f'<path d="M-16 -74L-35 -69L-16 -65Z" fill="{light}"/>'
        f'<circle cx="5" cy="-78" r="2" fill="{light}"/>'
        f'<path d="M-10 -58C0 -54 10 -56 18 -62C12 -56 2 -52 -8 -54Z" fill="{light}" opacity=".9"/>'
        f'<path d="M-16 20L-27 30L-7 25ZM14 20L26 30L6 25Z" fill="{dark}"/>'
        '</g>'
    )


def _scene_defs(p):
    return (
        "<defs>"
        f'<pattern id="{p}-hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(28)">'
        '<line x1="0" y1="0" x2="0" y2="7" stroke="var(--main)" stroke-width="1.15"/></pattern>'
        f'<pattern id="{p}-hatch-light" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(34)">'
        '<line x1="0" y1="0" x2="0" y2="8" stroke="var(--tone-light)" stroke-width="1.05"/></pattern>'
        f'<pattern id="{p}-cross" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(-18)">'
        '<path d="M0 0V12M0 0H12" fill="none" stroke="var(--tone-light)" stroke-width=".8" opacity=".8"/></pattern>'
        f'<pattern id="{p}-dot" width="9" height="9" patternUnits="userSpaceOnUse">'
        '<circle cx="2" cy="2.5" r="1.1" fill="var(--main)" opacity=".8"/>'
        '<circle cx="6.5" cy="7" r=".8" fill="var(--main)" opacity=".55"/></pattern>'
        f'<pattern id="{p}-dot-light" width="10" height="10" patternUnits="userSpaceOnUse">'
        '<circle cx="2" cy="2" r="1.05" fill="var(--tone-light)" opacity=".85"/>'
        '<circle cx="7" cy="7" r=".7" fill="var(--tone-light)" opacity=".5"/></pattern>'
        f'<pattern id="{p}-wave" width="26" height="11" patternUnits="userSpaceOnUse">'
        '<path d="M1 6c4-4 8-4 12 0s8 4 12 0" fill="none" stroke="var(--tone-light)" stroke-width="1.1" opacity=".55"/></pattern>'
        f'<pattern id="{p}-wave-dark" width="32" height="13" patternUnits="userSpaceOnUse">'
        '<path d="M1 7c5-4 10-4 15 0s10 4 15 0" fill="none" stroke="var(--tone-dark)" stroke-width="1.5" opacity=".42"/></pattern>'
        "</defs>"
    )


def _scene_ridge(p, rng):
    stars = _svg_stars(rng, 150, 370)
    sparkles = "".join(
        _svg_sparkle(x, y, s, "var(--tone-light)", op)
        for x, y, s, op in [(180, 82, 7, ".8"), (476, 58, 5, ".7"), (860, 104, 6, ".75"), (1320, 66, 6, ".8"), (650, 190, 4, ".55")]
    )
    pines_back = _svg_pine_row(
        rng,
        [(10, 280, 456, 44, 92, 16), (1110, 1440, 458, 48, 110, 18), (860, 1030, 490, 30, 58, 8)],
        "var(--main)", .86,
    )
    pines_front = _svg_pine_row(
        rng,
        [(0, 180, 610, 90, 160, 10), (1240, 1440, 620, 100, 175, 10)],
        "var(--tone-dark)", .96,
    )
    hills = [
        "M0 418C112 386 216 400 302 366C386 334 452 362 534 326C620 290 694 336 772 314C872 284 958 338 1048 316C1144 292 1238 334 1334 308C1384 296 1418 302 1440 292V640H0Z",
        "M0 478C112 438 214 448 316 420C424 392 512 410 622 378C712 352 784 386 864 380C972 366 1060 404 1160 392C1270 378 1354 402 1440 390V640H0Z",
        "M0 524C132 488 244 494 354 472C474 448 562 482 662 488C762 494 854 462 964 476C1082 490 1192 480 1302 464C1362 456 1412 464 1440 458V640H0Z",
    ]
    contours = (
        '<path d="M120 502C230 478 330 494 430 472M760 512C860 490 960 498 1060 478M1130 508C1220 492 1320 496 1410 480" '
        'fill="none" stroke="var(--tone-light)" stroke-width="1.6" opacity=".22"/>'
        '<path d="M244 424C310 404 374 416 440 396M650 414C716 394 780 408 846 400M1020 430C1090 412 1160 422 1230 410" '
        'fill="none" stroke="var(--tone-light)" stroke-width="1.2" opacity=".2"/>'
        '<path d="M0 566C180 540 370 552 560 536C750 520 930 548 1120 536C1260 526 1360 530 1440 522" '
        'fill="none" stroke="var(--tone-light)" stroke-width="1.2" opacity=".16"/>'
    )
    snow = (
        '<path d="M240 386C286 372 326 368 362 354M512 330C552 318 586 320 618 308M764 320C800 306 836 312 868 302" '
        'fill="none" stroke="var(--tone-light)" stroke-width="1.8" opacity=".24"/>'
        '<path d="M1016 330C1056 314 1090 320 1124 308M1290 318C1332 306 1370 312 1404 300M592 386C630 376 666 382 704 374" '
        'fill="none" stroke="var(--tone-light)" stroke-width="1.5" opacity=".2"/>'
        '<path d="M20 452C144 424 250 440 342 420M852 430C950 410 1040 430 1132 416" '
        'fill="none" stroke="var(--tone-light)" stroke-width="1.2" opacity=".16"/>'
    )
    mist = (
        '<path d="M0 514C220 496 402 514 604 500C822 484 1040 504 1440 486V512C1088 524 850 510 626 526C400 542 190 526 0 540Z" '
        'fill="var(--tone-light)" opacity=".06"/>'
        '<path d="M180 442C360 426 540 438 760 424C930 414 1100 430 1300 418C1130 438 960 434 770 442C560 452 370 448 180 458Z" '
        'fill="var(--tone-light)" opacity=".05"/>'
    )
    hiker = (
        _svg_hiker(700, 492, 1.35, "var(--tone-dark)", .35).replace('translate(700 492)', 'translate(706 497)')
        + _svg_hiker(700, 492, 1.35, "var(--tone-light)", .92)
    )
    return (
        '<rect width="1440" height="640" fill="var(--tone-dark)"/>'
        '<rect width="1440" height="380" fill="var(--tone-dark)"/>'
        + stars + sparkles +
        '<circle cx="1088" cy="136" r="138" fill="var(--tone-light)" opacity=".05"/>'
        '<circle cx="1088" cy="136" r="104" fill="var(--tone-light)" opacity=".08"/>'
        '<circle cx="1088" cy="136" r="72" fill="var(--tone-light)" opacity=".92"/>'
        '<circle cx="1088" cy="136" r="72" fill="url(#' + p + '-dot)" opacity=".12"/>'
        '<circle cx="1066" cy="116" r="14" fill="var(--tone-dark)" opacity=".1"/>'
        '<circle cx="1108" cy="156" r="19" fill="var(--tone-dark)" opacity=".08"/>'
        '<circle cx="1112" cy="108" r="8" fill="var(--tone-dark)" opacity=".1"/>'
        '<path d="M92 184C210 164 318 174 432 158M920 202C1030 186 1128 194 1232 176M260 112C352 96 442 106 520 90" '
        'fill="none" stroke="var(--tone-light)" stroke-width="1.4" opacity=".12"/>'
        + _svg_birds(rng, 4, 380, 940, 120, 250, "var(--tone-light)", ".4", .8) +
        f'<path d="{hills[0]}" fill="var(--main)" opacity=".26"/>'
        f'<path d="{hills[0]}" fill="url(#{p}-hatch-light)" opacity=".16"/>'
        f'<path d="{hills[1]}" fill="var(--main)" opacity=".5"/>'
        f'<path d="{hills[1]}" fill="url(#{p}-hatch-light)" opacity=".24"/>'
        f'<path d="{hills[2]}" fill="var(--main)" opacity=".78"/>'
        f'<path d="{hills[2]}" fill="url(#{p}-hatch)" opacity=".18"/>'
        + snow + contours + mist + pines_back +
        '<path d="M0 594C160 576 310 582 462 568C650 552 818 574 1000 566C1180 558 1320 574 1440 560V640H0Z" fill="var(--tone-dark)" opacity=".86"/>'
        + pines_front + hiker
    )


def _scene_field(p, rng):
    ground = (
        "M0 314C158 298 300 306 448 290C618 274 760 304 932 294C1110 286 1280 300 1440 284V640H0Z"
    )
    far_hills = (
        "M0 316C92 284 184 294 268 302C346 310 418 290 498 284C604 276 680 300 776 302C888 304 974 282 1084 278"
        "C1184 274 1306 296 1440 282V316H0Z"
    )
    hill_a = "M0 432C146 410 276 424 408 398C532 374 644 392 760 414C900 440 1028 432 1164 406C1268 386 1366 394 1440 386V640H0Z"
    hill_b = "M0 548C192 516 342 534 508 518C686 500 824 532 992 524C1154 516 1296 532 1440 510V640H0Z"
    furrows = []
    for idx in range(9):
        y0 = 390 + idx * 27
        drift = 18 + idx * 3
        furrows.append(
            f'<path d="M{-40 + idx * 24} {y0}C280 {y0 - drift} 520 {y0 + drift} 760 {y0 - 6}C1000 {y0 - drift} 1220 {y0 + drift} 1480 {y0 - 10}" '
            'fill="none" stroke="var(--main)" stroke-width="1.4" opacity=".22"/>'
        )
    fence = (
        '<g stroke="var(--main)" stroke-width="2.2" opacity=".55" stroke-linecap="round">'
        '<path d="M80 470L70 560M156 474L146 558M238 478L228 556"/>'
        '<path d="M76 494L232 498M74 524L232 528M70 552L230 552"/></g>'
    )
    rider = (
        '<ellipse cx="840" cy="556" rx="102" ry="16" fill="var(--main)" opacity=".16"/>'
        '<path d="M724 556C790 540 900 540 962 554C922 566 788 570 724 556Z" fill="var(--main)" opacity=".12"/>'
        + _svg_rider(838, 552, .78, "var(--main)", .96)
        + '<path d="M910 548C926 540 944 542 958 552C942 558 926 560 910 556Z" fill="var(--main)" opacity=".12"/>'
        + '<path d="M944 540C962 532 982 534 998 544C980 550 962 552 944 548Z" fill="var(--main)" opacity=".09"/>'
    )
    return (
        '<rect width="1440" height="640" fill="var(--main)"/>'
        '<circle cx="1082" cy="150" r="132" fill="var(--tone-light)" opacity=".12"/>'
        '<circle cx="1082" cy="150" r="82" fill="var(--tone-light)" opacity=".16"/>'
        '<circle cx="1082" cy="150" r="46" fill="var(--tone-light)" opacity=".7"/>'
        '<path d="M0 168C112 146 230 158 344 146C460 134 560 144 676 158C780 170 850 164 940 144" '
        'fill="none" stroke="var(--tone-light)" stroke-width="1.5" opacity=".16"/>'
        '<path d="M840 196C960 174 1090 180 1216 166C1300 158 1378 166 1440 158" '
        'fill="none" stroke="var(--tone-light)" stroke-width="1.4" opacity=".14"/>'
        '<path d="M60 242C190 226 290 236 408 224M1040 240C1140 228 1252 236 1352 222" '
        'fill="none" stroke="var(--tone-light)" stroke-width="1.2" opacity=".12"/>'
        + _svg_birds(rng, 9, 180, 1240, 112, 260, "var(--tone-light)", ".7", 1) +
        f'<path d="{far_hills}" fill="var(--tone-light)" opacity=".32"/>'
        f'<path d="{ground}" fill="var(--tone-light)"/>'
        f'<path d="{hill_a}" fill="var(--tone-light)"/>'
        f'<path d="{hill_a}" fill="url(#{p}-hatch)" opacity=".26"/>'
        f'<path d="{hill_b}" fill="var(--tone-light)"/>'
        f'<path d="{hill_b}" fill="url(#{p}-dot)" opacity=".38"/>'
        '<rect y="542" width="1440" height="98" fill="url(#' + p + '-dot)" opacity=".3"/>'
        + "".join(furrows) + fence + rider +
        '<path d="M0 624C220 604 450 616 690 606C920 596 1180 610 1440 598V640H0Z" fill="var(--main)" opacity=".9"/>'
        + _svg_grass(rng, [(0, 360, 632, 22, 12, 30), (1030, 1440, 630, 24, 12, 32)], "var(--tone-light)", ".7") +
        '<path d="M116 600C212 590 320 598 418 590M1108 604C1210 592 1312 600 1410 590" fill="none" stroke="var(--tone-light)" stroke-width="1.4" opacity=".35"/>'
    )


def _scene_dunes(p, rng):
    far_dune = (
        "M0 330C120 316 250 292 360 274C480 256 560 284 660 298C760 312 860 270 980 248C1120 222 1280 258 1440 280V640H0Z"
    )
    ridge = (
        "M0 456C200 422 360 382 520 346C660 314 780 292 900 306C1040 322 1220 352 1440 368V640H0Z"
    )
    near_dune = (
        "M0 510C180 480 330 450 520 470C680 486 820 530 980 560C1100 582 1240 590 1440 600V640H0Z"
    )
    contours = (
        '<path d="M90 430C260 398 420 368 580 336C694 314 786 300 870 306" fill="none" stroke="var(--main)" stroke-width="2" opacity=".35"/>'
        '<path d="M40 492C220 462 390 430 570 398C712 374 846 370 1010 388C1144 402 1288 420 1414 428" fill="none" stroke="var(--main)" stroke-width="1.6" opacity=".3"/>'
        '<path d="M130 548C320 512 492 488 680 496C834 502 1000 540 1176 570" fill="none" stroke="var(--tone-light)" stroke-width="1.8" opacity=".4"/>'
        '<path d="M20 588C228 558 420 536 612 540C814 544 1034 574 1260 598" fill="none" stroke="var(--tone-light)" stroke-width="1.6" opacity=".32"/>'
    )
    walker = (
        '<ellipse cx="716" cy="342" rx="34" ry="7" fill="var(--main)" opacity=".16"/>'
        + _svg_hiker(704, 338, 1.5, "var(--main)", .95)
    )
    footprints = (
        '<g fill="var(--main)" opacity=".55">'
        + "".join(
            f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="3.4" ry="1.7" transform="rotate({r} {x:.1f} {y:.1f})"/>'
            for x, y, r in [(640, 356, -8), (612, 358, -6), (584, 366, -12), (558, 376, -14), (532, 388, -18), (508, 402, -20)]
        )
        + "</g>"
    )
    tufts = _svg_grass(
        rng,
        [(120, 460, 414, 16, 10, 24), (760, 1040, 326, 12, 8, 20), (1080, 1400, 388, 16, 10, 24)],
        "var(--main)", ".82",
    )
    birds = _svg_birds(rng, 7, 180, 1280, 110, 230, "var(--main)", ".6", .9)
    return (
        '<rect width="1440" height="640" fill="var(--tone-light)"/>'
        '<circle cx="1110" cy="136" r="100" fill="none" stroke="var(--main)" stroke-width="1.5" opacity=".2"/>'
        '<circle cx="1110" cy="136" r="74" fill="var(--main)" opacity=".12"/>'
        '<circle cx="1110" cy="136" r="52" fill="var(--main)" opacity=".86"/>'
        '<path d="M0 238C128 220 230 230 340 220M1160 250C1260 236 1350 244 1440 232" fill="none" stroke="var(--main)" stroke-width="1.2" opacity=".2"/>'
        + birds +
        f'<path d="{far_dune}" fill="var(--main)" opacity=".93"/>'
        f'<path d="{far_dune}" fill="url(#{p}-hatch-light)" opacity=".28"/>'
        f'<path d="{ridge}" fill="var(--tone-light)"/>'
        f'<path d="{ridge}" fill="url(#{p}-dot)" opacity=".26"/>'
        + contours + footprints +
        f'<path d="{near_dune}" fill="var(--main)" opacity=".92"/>'
        f'<path d="{near_dune}" fill="url(#{p}-hatch-light)" opacity=".3"/>'
        '<rect y="600" width="1440" height="40" fill="var(--tone-light)"/>'
        '<rect y="600" width="1440" height="40" fill="url(#' + p + '-dot)" opacity=".4"/>'
        + walker + tufts +
        '<path d="M0 598C220 586 430 594 660 588C900 582 1170 594 1440 584V606C1180 614 920 604 680 610C440 616 220 608 0 618Z" fill="var(--tone-light)" opacity=".88"/>'
    )


def _scene_riders(p, rng):
    rays = []
    cx, cy = 720, 354
    import math
    for i in range(44):
        ang = (i / 44) * math.pi * 2 + 0.035
        inner = 170
        outer = 1360
        x1 = cx + math.cos(ang) * inner
        y1 = cy + math.sin(ang) * inner
        x2 = cx + math.cos(ang) * outer
        y2 = cy + math.sin(ang) * outer
        op = 0.16 + (i % 5) * 0.045
        w = 1.0 + (i % 3) * 0.45
        rays.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="var(--tone-light)" stroke-width="{w:.1f}" opacity="{op:.2f}"/>')
    ground = (
        "M0 364C150 354 300 364 470 358C660 350 780 366 970 362C1160 358 1310 348 1440 354V640H0Z"
    )
    ridges = []
    for idx in range(8):
        y0 = 396 + idx * 29
        bend = 16 + idx * 4
        ridges.append(
            f'<path d="M-30 {y0}C240 {y0 - bend} 460 {y0 + bend} 720 {y0 - 8}C960 {y0 - bend} 1210 {y0 + bend} 1470 {y0 - 12}" '
            'fill="none" stroke="var(--main)" stroke-width="1.5" opacity=".28"/>'
        )
    riders = []
    specs = [(588, 522, .56), (782, 548, .74), (1010, 566, .88)]
    for idx, (rx, ry, scale) in enumerate(specs):
        riders.append(
            f'<ellipse cx="{rx - 90 * scale:.1f}" cy="{ry + 2:.1f}" rx="{118 * scale:.1f}" ry="{15 * scale:.1f}" fill="var(--main)" opacity=".16"/>'
            '<path '
            f'd="M{rx - 250 * scale:.1f} {ry + 4:.1f}C{rx - 150 * scale:.1f} {ry - 12:.1f} {rx - 40 * scale:.1f} {ry - 6:.1f} {rx + 20 * scale:.1f} {ry + 3:.1f}'
            f'C{rx - 70 * scale:.1f} {ry + 18:.1f} {rx - 190 * scale:.1f} {ry + 18:.1f} {rx - 250 * scale:.1f} {ry + 4:.1f}Z" fill="var(--main)" opacity=".1"/>'
        )
        riders.append(_svg_rider(rx, ry, scale, "var(--main)", .97))
    dust = "".join(
        f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{r * .42:.1f}" fill="url(#{p}-dot)" opacity="{op}"/>'
        for x, y, r, op in [(720, 552, 70, .6), (900, 502, 58, .5), (1130, 566, 86, .55)]
    )
    return (
        '<rect width="1440" height="640" fill="var(--main)"/>'
        '<circle cx="720" cy="354" r="252" fill="none" stroke="var(--tone-light)" stroke-width="1.4" opacity=".18"/>'
        '<circle cx="720" cy="354" r="206" fill="none" stroke="var(--tone-light)" stroke-width="1.2" opacity=".14"/>'
        + "".join(rays) +
        '<circle cx="720" cy="354" r="152" fill="var(--tone-light)" opacity=".95"/>'
        '<circle cx="720" cy="354" r="152" fill="url(#' + p + '-dot)" opacity=".1"/>'
        '<path d="M0 354C110 336 220 344 330 350C420 354 500 340 610 348C680 352 760 348 840 346C960 342 1080 352 1200 350C1300 346 1370 350 1440 344V366H0Z" fill="var(--main)" opacity=".55"/>'
        + _svg_birds(rng, 8, 120, 1320, 80, 220, "var(--tone-light)", ".65", .9) +
        f'<path d="{ground}" fill="var(--tone-light)"/>'
        '<rect y="364" width="1440" height="276" fill="url(#' + p + '-hatch)" opacity=".12"/>'
        '<rect y="460" width="1440" height="180" fill="url(#' + p + '-dot)" opacity=".42"/>'
        + "".join(ridges) + dust + "".join(riders) +
        _svg_grass(rng, [(0, 300, 632, 18, 12, 28), (1120, 1440, 632, 18, 12, 28)], "var(--main)", ".78") +
        '<path d="M0 610C230 594 480 604 720 598C960 592 1200 604 1440 592V640H0Z" fill="var(--tone-light)"/>'
        '<path d="M0 610C230 594 480 604 720 598C960 592 1200 604 1440 592" fill="none" stroke="var(--main)" stroke-width="2" opacity=".35"/>'
    )


def _scene_ice(p, rng):
    glacier = (
        "M0 318L78 286L138 302L214 238L284 288L340 264L408 296L486 218L560 286L630 254L704 298L780 242L852 292"
        "L928 262L1002 296L1080 226L1152 282L1220 256L1298 290L1360 268L1440 284V348H0Z"
    )
    shelf = (
        "M0 466C168 450 318 446 468 470C624 494 752 520 900 512C1072 502 1238 474 1440 464V640H0Z"
    )
    floes = []
    for x, y, w, h in [(790, 404, 84, 18), (922, 452, 102, 22), (684, 480, 66, 16), (1110, 428, 116, 24), (1264, 492, 96, 20), (560, 398, 56, 13)]:
        floes.append(
            f'<path d="M{x} {y}l{w * .18:.1f} {-h:.1f}h{w * .52:.1f}l{w * .30:.1f} {h:.1f}l{-w * .22:.1f} {h * .45:.1f}'
            f'L{x + w * .16:.1f} {y + h * .38:.1f}Z" fill="var(--tone-light)"/>'
            f'<path d="M{x + w * .16:.1f} {y + h * .38:.1f}L{x + w:.1f} {y}h{-w * .2:.1f}l{-w * .18:.1f} {h * .55:.1f}Z" fill="var(--tone-dark)" opacity=".16"/>'
        )
    glacier_cracks = (
        '<path d="M486 218l26 76-36 14M780 242l18 70-30 18M1080 226l22 74-34 12M214 238l26 62-32 14" '
        'fill="none" stroke="var(--main)" stroke-width="1.6" opacity=".26"/>'
    )
    shelf_cracks = (
        '<path d="M468 470l54 36-42 22M900 512l-28 44 54 18M1090 498l40 28-18 36M250 476l36 28-26 26M650 508l-22 34 40 12" '
        'fill="none" stroke="var(--main)" stroke-width="2" opacity=".35" stroke-linecap="round"/>'
    )
    penguins = (
        _svg_penguin(146, 458, .88) + _svg_penguin(224, 452, 1.02) + _svg_penguin(314, 456, .76)
        + _svg_penguin(402, 464, .96) + _svg_penguin(486, 478, .82) + _svg_penguin(560, 489, .68)
        + _svg_penguin(640, 500, .56)
    )
    colony = "".join(
        f'<path d="M{x:.1f} {326:.1f}q2 -10 5 0q-2 4 -5 0Z" fill="var(--tone-dark)" opacity=".72"/>'
        for x in [906, 922, 938, 956, 972, 990, 1008, 1026, 1044]
    )
    return (
        '<rect width="1440" height="640" fill="var(--main)"/>'
        '<circle cx="1190" cy="118" r="82" fill="var(--tone-light)" opacity=".14"/>'
        '<circle cx="1190" cy="118" r="46" fill="var(--tone-light)" opacity=".72"/>'
        '<path d="M0 176C120 160 230 168 340 158M820 122C920 108 1020 116 1120 102" fill="none" stroke="var(--tone-light)" stroke-width="1.4" opacity=".16"/>'
        + _svg_birds(rng, 6, 140, 1260, 90, 210, "var(--tone-light)", ".6", .9) +
        f'<path d="{glacier}" fill="var(--tone-light)" opacity=".95"/>'
        f'<path d="{glacier}" fill="url(#{p}-hatch)" opacity=".22"/>'
        '<path d="M214 238L270 334H332L284 288ZM486 218L520 338H590L560 286ZM1080 226L1034 344H1112L1152 282Z" fill="var(--main)" opacity=".18"/>'
        + glacier_cracks + colony +
        '<rect y="326" width="1440" height="314" fill="var(--main)"/>'
        '<rect y="326" width="1440" height="314" fill="url(#' + p + '-wave-dark)" opacity=".55"/>'
        '<rect y="336" width="1440" height="304" fill="url(#' + p + '-wave)" opacity=".75"/>'
        '<path d="M0 342C220 350 420 344 620 336C860 326 1080 334 1440 340V352C1100 348 860 342 640 352C420 360 220 356 0 356Z" fill="var(--tone-light)" opacity=".45"/>'
        + "".join(floes) +
        '<path d="M0 466C168 450 318 446 468 470C624 494 752 520 900 512C1072 502 1238 474 1440 464V640H0Z" fill="var(--tone-light)"/>'
        '<path d="M0 466C168 450 318 446 468 470C624 494 752 520 900 512C1072 502 1238 474 1440 464" fill="none" stroke="var(--main)" stroke-width="4" opacity=".32"/>'
        f'<path d="{shelf}" fill="url(#{p}-dot)" opacity=".24"/>'
        + shelf_cracks + penguins +
        '<path d="M0 606C260 584 520 594 780 580C1000 568 1210 582 1440 568V640H0Z" fill="var(--tone-light)"/>'
        '<path d="M0 606C260 584 520 594 780 580C1000 568 1210 582 1440 568" fill="none" stroke="var(--main)" stroke-width="2" opacity=".28"/>'
        + _svg_grass(rng, [(0, 140, 622, 14, 8, 20)], "var(--main)", ".35")
    )


def art_scene_svg(scene):
    """Wide, duotone editorial landscape illustrations for footer bands and covers."""
    visual = SCENE_ALIASES.get(scene, scene)
    if visual not in ("ridge", "field", "dunes", "riders", "ice"):
        visual = "ridge"
    p = "art-" + visual
    rng = random.Random({"ridge": 11, "field": 23, "dunes": 37, "riders": 53, "ice": 71}[visual])
    builders = {
        "ridge": _scene_ridge,
        "field": _scene_field,
        "dunes": _scene_dunes,
        "riders": _scene_riders,
        "ice": _scene_ice,
    }
    body = builders[visual](p, rng)
    return (
        f'<svg class="art-svg" viewBox="0 0 1440 640" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false" data-scene="{esc(scene)}" shape-rendering="geometricPrecision">'
        + _scene_defs(p) + body + "</svg>"
    )


def art_html(art_render, asset_prefix="", layout=None):
    mode = art_render.get("mode", "none")
    if mode == "none":
        return ""
    layout = layout or art_render.get("layout") or "hero"
    if layout not in ART_LAYOUTS:
        layout = "hero"
    contrast = "scrim" if layout == "cover" else "contained"
    cls = f"art art--{layout}"
    if mode == "image":
        asset = esc(asset_prefix + str(art_render.get("asset", "")))
        alt = esc(art_render.get("alt", ""))
        focal = esc(art_render.get("focal", "50% 50%"))
        return (
            f'<div class="{cls}" data-art="image" data-edit="art" data-layout="{layout}" data-focal="{focal}" data-contrast="{contrast}">'
            f'<img class="art-img" src="{asset}" alt="{alt}" width="800" height="600" style="object-position:{focal}" loading="lazy" decoding="async">'
            "</div>"
        )
    scene = art_render.get("scene") if art_render.get("scene") in SCENES else "field"
    return (
        f'<div class="{cls}" data-art="scene" data-edit="art" data-layout="{layout}" data-scene="{esc(scene)}" data-focal="{esc(art_render.get("focal", "50% 50%"))}" data-contrast="{contrast}" aria-hidden="true">'
        + art_scene_svg(scene) + "</div>"
    )


def nav_items(design):
    brief = design.get("brief") or {}
    task = design.get("task") or {}
    sections = brief.get("sections") or []
    states = task.get("states") or []
    items = []
    if task.get("type") == "landing":
        labels = {
            "rows": "Method", "steps": "Steps", "split": "How it works", "band": "Details",
            "pricing": "Pricing", "faq": "Questions", "cta": "Start",
        }
        for idx, sec in enumerate(sections[:3]):
            items.append((labels.get(sec.get("type"), "Section"), f"#sec-{idx}"))
        if len(items) < 3:
            for extra in [("Overview", "#main"), ("Start", "#main")]:
                if len(items) < 3 and all(label != extra[0] for label, _ in items):
                    items.append(extra)
    else:
        items.append(("Overview", "#main"))
        for state in states[:2]:
            items.append((str(state.get("label") or "State"), f"#state-{state.get('id')}"))
        while len(items) < 3:
            items.append(("Details", "#main"))
    return items[:3]


def main_target(design):
    brief = design.get("brief") or {}
    task = design.get("task") or {}
    if task.get("type") == "landing":
        if brief.get("sections"):
            return "sec-0"
        return "main"
    if task.get("states"):
        return "sec-states"
    return "main"


def render_nav(design, resolved):
    brief = design.get("brief") or {}
    mark = brand_mark_html(brief, 0)
    links = "".join(
        f'<a href="{esc(href)}">{esc(label)}</a>' for label, href in nav_items(design)
    )
    return (
        '<header class="topbar"><div class="wrap nav-row">'
        f'<div class="brand">{mark}<span>{esc(brief.get("brand", ""))}</span></div>'
        f'<nav class="nav" aria-label="Primary">{links}</nav>'
        "</div></header>"
    )


def render_artifact(design, resolved):
    brief = design.get("brief") or {}
    task = design.get("task") or {}
    app = brief.get("app") or {}
    target = main_target(design)
    artifact_kind = resolved["values"].get("artifact")
    if artifact_kind == "none":
        return ""
    if not app:
        facts = brief.get("facts") or []
        return (
            '<div class="artifact" data-artifact>'
            f'<div class="artifact-head">{brand_mark_html(brief, 2)}'
            f'<h2 class="artifact-title">{esc(brief.get("brand", "Product"))}</h2></div>'
            + proof_list_html(facts, "artifact-proof")
            + "</div>"
        )
    label = (app.get("label") or "Primary screen").strip()
    meta = (app.get("meta") or "").strip()
    action = (app.get("action") or "").strip()
    alt_action = (app.get("altAction") or "").strip()
    note = (app.get("note") or "").strip()
    fields = [str(f).strip() for f in (app.get("fields") or []) if str(f).strip()]
    lines = [str(line).strip() for line in (app.get("lines") or []) if str(line).strip()]
    head = (
        '<div class="artifact-head">' + brand_mark_html(brief, 3)
        + f'<div><h2 class="artifact-title" id="artifact-title">{esc(label)}</h2>'
        + (f'<p class="artifact-meta">{esc(meta)}</p>' if meta else "")
        + "</div></div>"
    )
    body = ""
    if fields:
        body += '<div class="artifact-fields">'
        for idx, field in enumerate(fields):
            fid = f"artifact-field-{idx}"
            body += (
                f'<div class="field"><label for="{fid}">{esc(field)}</label>'
                f'<input id="{fid}" name="field-{idx}" type="text" autocomplete="off"></div>'
            )
        body += "</div>"
    elif lines:
        body += '<ul class="artifact-lines">' + "".join(f"<li>{esc(line)}</li>" for line in lines) + "</ul>"
    actions = ""
    if action or alt_action:
        actions = '<div class="artifact-actions">'
        if action:
            actions += f'<a class="btn btn-primary" href="#{esc(target)}">{esc(action)}</a>'
        if alt_action:
            actions += f'<a class="btn btn-quiet" href="#{esc(target)}">{esc(alt_action)}</a>'
        actions += "</div>"
    note_html = f'<p class="artifact-note">{esc(note)}</p>' if note else ""
    return f'<div class="artifact" data-artifact data-edit="artifact" aria-labelledby="artifact-title">{head}{body}{actions}{note_html}</div>'


def render_hero(design, resolved, include_secondary=True, asset_prefix=""):
    brief = design.get("brief") or {}
    values = resolved["values"]
    comp = values["composition"]
    typo = values["typography"]
    copy_block = resolved["copy"]
    art_render = resolved.get("art_render") or {"mode": "none"}
    artifact = render_artifact(design, resolved)
    facts = brief.get("facts") or []
    ledger_mode = comp == "ledger-split"
    ledger_html = ""
    if ledger_mode and facts:
        ledger_html = proof_list_html(facts, "ledger")
    show_facts_in_copy = bool(facts) and not ledger_mode
    target = main_target(design)
    art_layout = art_render.get("layout") or "hero"
    if art_layout not in ART_LAYOUTS:
        art_layout = "hero"
    art_in_hero = art_layout in ("hero", "cover")
    art = art_html(art_render, asset_prefix, layout=art_layout) if art_in_hero else ""
    has_media = bool(artifact or ledger_html or (art and art_layout == "hero"))
    copy_parts = [
        f'<h1 data-edit="copy.headline">{esc(copy_block.get("headline", ""))}</h1>',
        f'<p class="lead" data-edit="copy.lead">{esc(copy_block.get("lead", ""))}</p>',
    ]
    if brief.get("differentiator"):
        copy_parts.append(
            f'<p class="diff">{icon_html(CHECK_ICON, "diff-ic")}<span>{esc(brief["differentiator"])}</span></p>'
        )
    acts = [f'<a class="btn btn-primary" data-edit="copy.primary" href="#{esc(target)}">{esc(copy_block.get("primary", ""))}</a>']
    secondary_label = (copy_block.get("secondary") or "").strip()
    if secondary_label:
        acts.append(f'<a class="btn btn-quiet" data-edit="copy.secondary" href="#main">{esc(secondary_label)}</a>')
    copy_parts.append('<div class="acts">' + "".join(acts) + "</div>")
    if show_facts_in_copy:
        copy_parts.append(proof_list_html(facts, "proof-list"))
    copy_html = '<div class="hero-copy">' + "".join(copy_parts) + "</div>"
    media_html = ""
    if has_media:
        stack = ""
        if artifact or ledger_html:
            stack = '<div class="stage-stack">' + artifact + ledger_html + "</div>"
        stage_attr = ' data-edit="art"' if (art and art_layout == "hero") else ""
        media_html = f'<div class="media-stage"{stage_attr}>' + (art if art_layout == "hero" else "") + stack + "</div>"
    hero_classes = (
        f"hero hero--{esc(comp)} typo-{esc(typo.get('display', 'editorial'))} typo-align-{esc(typo.get('align', 'left'))}"
    )
    if art_layout == "cover" and art:
        hero_classes += " hero--art-cover"
    if has_media:
        inner = f'<div class="hero-grid">{copy_html}{media_html}</div>'
    else:
        inner = copy_html
    inner = inner.replace("<h1", '<h1 id="hero-title"', 1)
    section_extra = ""
    if art_layout == "cover" and art:
        section_extra = f' data-art-layout="cover" data-edit="art"'
    else:
        section_extra = ' data-edit="style"'
    art_prefix = art if art_layout == "cover" else ""
    return (
        f'<section class="{hero_classes}" aria-labelledby="hero-title"{section_extra}>'
        f'{art_prefix}<div class="wrap">{inner}</div></section>'
    )


def render_section(sec, idx, include_id=True):
    stype = sec.get("type")
    title = esc(sec.get("title", ""))
    sid = f' id="sec-{idx}"' if include_id else ""
    body = ""
    if stype in ("rows", "steps"):
        items = sec.get("items") or []
        rows = []
        for item in items:
            if not isinstance(item, dict):
                continue
            rows.append(
                f'<li class="row"><h3>{esc(item.get("title", ""))}</h3>'
                f'<p>{esc(item.get("body", ""))}</p></li>'
            )
        body = f'<ul class="row-list">' + "".join(rows) + "</ul>"
    elif stype == "split":
        bullets = sec.get("bullets") or []
        body = f'<p class="sec-lead">{esc(sec.get("body", ""))}</p>'
        if bullets:
            body += '<ul class="bullet-list">' + "".join(
                f'<li>{icon_html(CHECK_ICON)}<span>{esc(x)}</span></li>' for x in bullets
            ) + "</ul>"
    elif stype == "band":
        points = sec.get("points") or []
        body = f'<p class="sec-lead">{esc(sec.get("body", ""))}</p>'
        if points:
            body += '<ul class="bullet-list">' + "".join(
                f'<li>{icon_html(DOT_ICON)}<span>{esc(x)}</span></li>' for x in points
            ) + "</ul>"
    elif stype == "pricing":
        rows = []
        for item in sec.get("items") or []:
            if not isinstance(item, dict):
                continue
            features = item.get("features") or []
            feat_html = ""
            if features:
                feat_html = '<ul class="price-features">' + "".join(
                    f'<li><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">{CHECK_ICON}</svg><span>{esc(x)}</span></li>'
                    for x in features
                ) + "</ul>"
            rows.append(
                '<div class="price-row"><div>'
                f'<h3 class="price-name">{esc(item.get("name", ""))}</h3>'
                f'<p class="price-value">{esc(item.get("price", ""))}</p></div><div>'
                + (f'<p class="price-detail">{esc(item.get("detail", ""))}</p>' if item.get("detail") else "")
                + feat_html + "</div></div>"
            )
        body = '<div class="price-list">' + "".join(rows) + "</div>"
    elif stype == "faq":
        items = []
        for item in sec.get("items") or []:
            if not isinstance(item, dict):
                continue
            q = item.get("q", item.get("question", ""))
            a = item.get("a", item.get("answer", ""))
            items.append(f'<details class="faq-item"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>')
        body = '<div class="faq-list">' + "".join(items) + "</div>"
    elif stype == "cta":
        action = (sec.get("action") or "").strip()
        body = f'<p class="sec-lead">{esc(sec.get("body", ""))}</p>'
        if action:
            body += f'<a class="btn btn-primary" href="#main">{esc(action)}</a>'
    cls = "secondary sec-cta" if stype == "cta" else "secondary"
    inner = (
        f'<div class="wrap">{"" if stype == "faq" else ""}'
        f'<div class="sec-head"><h2 class="sec-title">{title}</h2></div>{body}</div>'
    )
    return f'<section class="{cls}"{sid} data-edit="style">{inner}</section>'


def render_states(design, states, section_id="sec-states", id_prefix="state-"):
    if not states:
        return ""
    rows = []
    for state in states:
        if not isinstance(state, dict):
            continue
        sid = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(state.get("id", "state")))
        action = (state.get("action") or "").strip()
        action_html = f'<a class="btn btn-quiet" href="#main">{esc(action)}</a>' if action else ""
        rows.append(
            f'<article class="state-row" id="{esc(id_prefix)}{esc(sid)}">'
            f'<span class="chip">{esc(state.get("label", ""))}</span>'
            f'<h3 class="state-title">{esc(state.get("title", ""))}</h3>'
            f'<p class="state-body">{esc(state.get("body", ""))}</p>{action_html}</article>'
        )
    return (
        f'<section class="secondary" id="{esc(section_id)}" aria-label="States"><div class="wrap">'
        '<div class="state-list">' + "".join(rows) + "</div></div></section>"
    )


def render_extra_screen(design, screen, index):
    """Render an additional brief screen (label plus its own sections/states)."""
    if not isinstance(screen, dict):
        return ""
    sid = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(screen.get("id") or f"screen-{index}"))
    label = str(screen.get("label") or screen.get("id") or f"Screen {index}").strip()
    parts = []
    own_sections = screen.get("sections") if isinstance(screen.get("sections"), list) else []
    own_states = screen.get("states") if isinstance(screen.get("states"), list) else []
    if own_sections or own_states:
        parts.append(
            f'<div class="wrap screen-head" id="screen-{esc(sid)}"><div class="sec-head">'
            f'<h2 class="sec-title">{esc(label)}</h2></div></div>'
        )
    else:
        parts.append(
            f'<section class="secondary" id="screen-{esc(sid)}"><div class="wrap"><div class="sec-head">'
            f'<h2 class="sec-title">{esc(label)}</h2></div></div></section>'
        )
    for j, sec in enumerate(own_sections):
        if isinstance(sec, dict):
            parts.append(render_section(sec, 100 + index * 20 + j, include_id=True))
    if own_states:
        parts.append(render_states(design, own_states, section_id=f"screen-{sid}-states", id_prefix=f"screen-{sid}-state-"))
    return "".join(parts)


def render_footer(design, resolved, asset_prefix=""):
    brief = design.get("brief") or {}
    links = "".join(
        f'<a href="{esc(href)}">{esc(label)}</a>' for label, href in nav_items(design)
    )
    art_render = resolved.get("art_render") or {}
    layout = art_render.get("layout") or "hero"
    art = art_html(art_render, asset_prefix, layout=layout) if art_render.get("mode", "none") != "none" and layout == "footer" else ""
    cls = "foot foot--art" if art else "foot"
    foot_art = f'<div class="foot-art" data-edit="art">{art}</div>' if art else ""
    return (
        f'<footer class="{cls}" id="footer"><div class="wrap foot-row">'
        f'<div><div class="brand">{brand_mark_html(brief, 1)}<span>{esc(brief.get("brand", ""))}</span></div>'
        f'<p>{esc(brief.get("lead", ""))}</p></div>'
        f'<nav class="foot-links" aria-label="Footer">{links}</nav>'
        f'</div>{foot_art}</footer>'
    )


def render_document(design, resolved, mode="frame", frame_id=None, asset_prefix=""):
    brief = design.get("brief") or {}
    task = design.get("task") or {}
    values = resolved["values"]
    colour = values["colour"]
    theme = colour.get("mode", "system")
    theme_attr = f' data-theme="{esc(theme)}"' if theme in ("light", "dark") else ""
    body_class = (
        f"frame field-{esc(colour.get('field', 'bg'))} accent-{esc(colour.get('accentWeight', 'visible'))} "
        f"density-{esc(values.get('density', 'comfortable'))} motion-{esc(values.get('motion', 'instant'))}"
        + (" " + " ".join(style_body_classes(resolved.get("styles") or {})) if resolved.get("styles") else "")
    )
    css = token_css(resolved) + "\n" + FRAME_CSS
    head = (
        "<!doctype html>\n"
        f'<html lang="{esc(brief.get("lang", "en"))}"{theme_attr}>\n<head>\n'
        '<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<title>{esc(brief.get("brand", ""))}: {esc(resolved["copy"].get("headline", ""))}</title>\n'
        f'<meta name="description" content="{esc(resolved["copy"].get("lead", ""))}">\n'
        f'<link rel="icon" href="{favicon_data_uri(resolved["main"], 0)}">\n'
        + font_link(resolved["font"])
        + "<style>\n" + css + "\n</style>\n</head>\n"
    )
    skip = '<a class="skip" href="#main">Skip to content</a>'
    nav = render_nav(design, resolved)
    hero = render_hero(design, resolved, asset_prefix=asset_prefix)
    sections = brief.get("sections") or []
    states = task.get("states") or []
    ttype = task.get("type", "landing")
    extras = ""
    if mode == "frame":
        if ttype == "landing":
            if sections:
                extras += render_section(sections[0], 0, include_id=True)
        else:
            if states:
                extras += render_states(design, states[:1])
            elif sections:
                extras += render_section(sections[0], 0, include_id=True)
    else:
        screens = task.get("screens") if isinstance(task.get("screens"), list) else []
        if ttype == "landing":
            for idx, sec in enumerate(sections):
                extras += render_section(sec, idx, include_id=True)
        else:
            if states:
                extras += render_states(design, states)
            for idx, sec in enumerate(sections):
                extras += render_section(sec, idx, include_id=True)
        for idx, screen in enumerate(screens[1:], 1):
            extras += render_extra_screen(design, screen, idx)
    art_render = resolved.get("art_render") or {}
    show_frame_footer = (
        mode != "frame"
        or (art_render.get("mode", "none") != "none" and art_render.get("layout") == "footer")
    )
    footer = render_footer(design, resolved, asset_prefix=asset_prefix) if show_frame_footer else ""
    attr = f' data-frame="{esc(frame_id)}"' if frame_id else ' data-final="true"'
    body = (
        f'<body class="{body_class}"{attr}>\n{skip}\n{nav}\n'
        f'<main id="main">{hero}{extras}</main>\n{footer}\n</body>\n</html>\n'
    )
    return head + body


# --------------------------------------------------------------------------- board

BOARD_CSS = r"""
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--text);font-family:var(--font-sans,ui-sans-serif,system-ui,sans-serif);font-size:15px;line-height:1.5;-webkit-font-smoothing:antialiased}
h1,h2,h3,p,ul,ol,fieldset,legend{margin:0}
ul,ol{padding:0;list-style:none}
a{color:inherit}
button,input,select,textarea{font:inherit}
.skip{position:absolute;left:-9999px;top:8px;z-index:20;display:inline-flex;align-items:center;min-height:44px;padding:10px 14px;background:var(--surface);color:var(--text);border-radius:var(--radius);text-decoration:none}
.skip:focus{left:12px}
:focus-visible{outline:2px solid var(--main);outline-offset:3px}
.wrap{width:100%;max-width:1440px;margin-inline:auto;padding-inline:clamp(16px,2.4vw,28px)}
.top{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;padding-block:16px;border-bottom:1px solid var(--border)}
.brand{display:inline-flex;align-items:center;gap:10px;font-size:16px;font-weight:600;letter-spacing:-.01em}
.brand-mark{width:32px;height:32px;display:grid;place-items:center;padding:0;line-height:1;background:var(--main);color:var(--on-main);border-radius:var(--radius)}
.brand-mark svg{width:18px;height:18px}
.top-actions{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:44px;padding:0 16px;border:1px solid transparent;border-radius:var(--radius);font:inherit;font-size:14px;font-weight:600;line-height:1.2;text-align:center;text-decoration:none;cursor:pointer}
.btn-primary{background:var(--main);color:var(--on-main)}
.btn-primary:hover{background:var(--main-hover)}
.btn-quiet{background:transparent;color:var(--text);border-color:var(--border-strong)}
.btn-quiet:hover{border-color:var(--text)}
.board-head{padding-block:24px 18px;max-width:880px}
.board-head h1{font-size:clamp(28px,3.2vw,40px);line-height:1.1;letter-spacing:-.025em;font-weight:600}
.board-head p{margin-top:10px;font-size:16px;color:var(--text-muted);max-width:66ch;text-wrap:pretty}
.tabs{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px;padding-bottom:16px;border-bottom:1px solid var(--border)}
.tab{display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:44px;padding:0 12px;border:1px solid var(--border-strong);border-radius:var(--radius);background:transparent;color:var(--text);font-size:13px;font-weight:600;cursor:pointer;text-align:center}
.tab[aria-selected="true"]{background:var(--surface-active);border-color:var(--text)}
.tab:hover{border-color:var(--text)}
.board-grid{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(360px,.65fr);gap:24px;align-items:start;padding-block:24px 48px}
.preview-pane,.side-pane{min-width:0}
.preview-pane{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:16px}
@media (min-width:1160px){.preview-pane{padding:22px}}
.preview-head{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;margin-bottom:12px}
.preview-head h2{font-size:18px;line-height:1.25;font-weight:600;letter-spacing:-.01em}
.preview-head a{display:inline-flex;align-items:center;min-height:44px;min-width:44px;justify-content:center;padding:0 8px;font-size:14px;color:var(--text-muted);text-decoration:underline;text-underline-offset:4px}
.preview-frame{width:100%;height:640px;border:1px solid var(--border);border-radius:var(--radius);background:var(--bg);display:block}
.preview-note{margin-top:10px;font-size:13px;color:var(--text-muted);max-width:70ch}
.panel{background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);padding:18px;margin-bottom:16px}
.panel h2{font-size:18px;line-height:1.25;font-weight:600;letter-spacing:-.01em;margin-bottom:6px}
.panel h3{font-size:15px;line-height:1.3;font-weight:600}
.panel p{font-size:14px;line-height:1.5;color:var(--text-muted);max-width:66ch}
.panel p + p{margin-top:6px}
.compare{display:grid;gap:0;margin-top:14px}
.compare-row{padding:12px 0;border-top:1px solid var(--border)}
.compare-row h3{font-size:13px;font-weight:600;letter-spacing:.01em;color:var(--text-muted)}
.compare-values{display:grid;gap:5px;margin-top:6px}
.compare-values li{display:grid;grid-template-columns:minmax(0,140px) minmax(0,1fr);gap:10px;font-size:13px;line-height:1.45}
.compare-values b{font-weight:600;color:var(--text)}
.compare-values span{color:var(--text-muted);overflow-wrap:anywhere}
.questions{display:grid;gap:0;margin-top:12px}
.question{padding:14px 0;border-top:1px solid var(--border)}
.question:first-child{border-top:0}
.question-prompt{margin-top:4px;font-size:14px;color:var(--text-muted)}
.question-rec{margin-top:6px;font-size:13px;color:var(--text)}
.question-rec b{font-weight:600}
.control{display:grid;gap:5px;margin-top:8px}
.control label,.control > span.lbl{display:block;font-size:13px;line-height:1.3;font-weight:600;color:var(--text)}
.select-wrap{position:relative;display:block}
.select-wrap select{appearance:none;-webkit-appearance:none;width:100%;min-height:44px;padding:10px 40px 10px 12px;border:1px solid var(--border-strong);border-radius:var(--radius);background:var(--bg);color:var(--text);font-size:14px;line-height:1.2}
.select-wrap select:focus{border-color:var(--main)}
.select-wrap .chev{position:absolute;right:14px;top:50%;transform:translateY(-50%);width:16px;height:16px;pointer-events:none;color:var(--text-muted)}
.select-wrap .chev svg{width:16px;height:16px}
.edit-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:12px}
.edit-grid .control{margin-top:0}
.control input,.control textarea{width:100%;min-height:44px;padding:10px 12px;border:1px solid var(--border-strong);border-radius:var(--radius);background:var(--bg);color:var(--text);font-size:14px;line-height:1.35}
.control textarea{min-height:76px;resize:vertical}
.control input:focus,.control textarea:focus{border-color:var(--main)}
.swatch{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:8px;font-size:13px;color:var(--text-muted)}
.swatch i{display:inline-block;width:28px;height:28px;border-radius:var(--radius);background:var(--main);border:1px solid var(--border-strong)}
.status{margin-top:10px;font-size:13px;line-height:1.4;color:var(--text-muted);min-height:18px}
.export-row{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.help{margin-top:10px;font-size:13px;line-height:1.5;color:var(--text-muted)}
.foot{padding-block:20px 32px;border-top:1px solid var(--border);font-size:13px;color:var(--text-muted)}
@media (max-width:1160px){
  .board-grid{grid-template-columns:minmax(0,1fr)}
  .preview-frame{height:560px}
}
@media (max-width:760px){
  .preview-frame{height:520px}
  .edit-grid{grid-template-columns:minmax(0,1fr)}
  .compare-values li{grid-template-columns:minmax(0,1fr);gap:0}
  .panel{padding:16px}
  .top{padding-block:12px}
  .tab{flex:1 1 auto}
}
.editor-top{padding-block:10px 8px}
.editor-top-inner{display:flex;align-items:center;justify-content:space-between;gap:8px 12px;flex-wrap:wrap}
.editor-top .brand{font-size:15px}
.editor-top .tabs{margin:0;padding:0;border:0;order:2}
.editor-top .tab{min-height:40px;padding:0 10px;font-size:12px}
.editor-top .top-actions{order:3}
.editor-top .btn{min-height:40px;padding:0 12px;font-size:13px}
.editor-main{padding-block:0 28px}
.editor-workspace{display:grid;grid-template-columns:190px minmax(0,1fr) 348px;align-items:start;border:1px solid var(--border);border-top:0;background:var(--surface);min-height:calc(100vh - 96px)}
.layers-panel{padding:14px 10px 16px;border-right:1px solid var(--border);background:var(--surface);align-self:stretch}
.side-head{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:0 6px 10px;margin-bottom:8px;border-bottom:1px solid var(--border)}
.side-eyebrow{font-size:12px;line-height:1.2;font-weight:700;letter-spacing:.04em;color:var(--text-muted)}
.side-count{font-size:12px;color:var(--text-muted)}
.layers-hint{margin-top:10px;padding:0 6px;font-size:12px;line-height:1.45;color:var(--text-muted)}
.canvas-shell{min-width:0;padding:0 14px 10px;background:var(--surface)}
.canvas-toolbar{display:flex;align-items:flex-end;justify-content:space-between;gap:12px 18px;flex-wrap:wrap;margin-bottom:12px}
.canvas-title{max-width:56ch}
.canvas-title h2{font-size:clamp(20px,2.2vw,26px);line-height:1.2;font-weight:600;letter-spacing:-.02em}
.canvas-hint{margin-top:4px;font-size:13px;line-height:1.45;color:var(--text-muted)}
.quick-select{display:grid;gap:3px}
.quick-btn{display:flex;align-items:center;justify-content:flex-start;gap:9px;min-height:44px;min-width:44px;padding:0 9px;border:1px solid transparent;border-radius:var(--radius);background:transparent;color:var(--text);font:inherit;font-size:13px;font-weight:500;line-height:1.2;text-align:left;cursor:pointer}
.quick-btn::before{content:"";width:9px;height:9px;flex:none;border:1.5px solid currentColor;border-radius:2px;opacity:.65}
.quick-btn:hover{background:var(--surface-active);border-color:var(--border)}
.quick-btn[aria-pressed="true"]{background:color-mix(in srgb,var(--main) 13%,var(--surface));color:var(--text);border-color:color-mix(in srgb,var(--main) 45%,var(--border))}
.quick-btn[aria-pressed="true"]::before{background:var(--main);border-color:var(--main)}
.open-frame{display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:44px;padding:0 8px;font-size:13px;color:var(--text-muted);text-decoration:underline;text-underline-offset:4px;border-radius:var(--radius)}
.canvas-stage{position:relative;width:100%;height:clamp(560px,calc(100vh - 250px),880px);padding:18px;background:color-mix(in srgb,var(--text) 7%,var(--bg-subtle));border:1px solid var(--border);border-radius:var(--radius);overflow:hidden;isolation:isolate}
.editor-frame{width:100%;height:100%;border:1px solid var(--border-strong);border-radius:0;background:var(--bg);display:block;box-shadow:0 10px 30px color-mix(in srgb,var(--text) 14%,transparent)}
.hover-box,.select-box{position:absolute;z-index:4;pointer-events:none;border-radius:0;box-sizing:border-box}
.hover-box{border:1.5px solid var(--main);background:color-mix(in srgb,var(--main) 7%,transparent)}
.select-box{border:2px solid var(--main);box-shadow:0 0 0 1px color-mix(in srgb,var(--main) 35%,transparent)}
.select-box .handle{position:absolute;width:9px;height:9px;background:var(--surface);border:2px solid var(--main);border-radius:0;box-sizing:border-box}
.select-box .handle.tl{left:-5px;top:-5px}.select-box .handle.tr{right:-5px;top:-5px}
.select-box .handle.bl{left:-5px;bottom:-5px}.select-box .handle.br{right:-5px;bottom:-5px}
.box-label{position:absolute;left:0;top:0;transform:translateY(-100%);display:inline-block;padding:3px 7px;border-radius:4px 4px 4px 0;background:var(--main);color:var(--on-main);font-size:12px;font-weight:600;line-height:1.2;white-space:nowrap}
.select-box.label-inside .box-label,.hover-box.label-inside .box-label{transform:none;top:2px;left:2px;border-radius:4px}
.inspector{position:sticky;top:0;z-index:6;align-self:start;width:auto;max-height:calc(100vh - 70px);overflow:auto;padding:16px;background:var(--surface);color:var(--text);border:0;border-left:1px solid var(--border);border-radius:0;box-shadow:none}
.inspector-empty{margin:0 0 12px;font-size:13px;line-height:1.5;color:var(--text-muted)}
.range-head{display:flex;align-items:center;justify-content:space-between;gap:10px}
.range-head label{display:block;font-size:12px;line-height:1.3;font-weight:600;color:var(--text)}
.range-head output{font-size:12px;font-weight:600;color:var(--text-muted);font-variant-numeric:tabular-nums}
.inspector input[type="range"]{width:100%;min-height:28px;margin:4px 0 0;padding:0;accent-color:var(--main)}
.inspector-head{display:flex;align-items:flex-start;justify-content:space-between;gap:10px;margin-bottom:10px}
.inspector-eyebrow{margin:0;font-size:12px;line-height:1.2;font-weight:600;color:var(--text-muted)}
.inspector-head h3{font-size:17px;line-height:1.25;font-weight:600;letter-spacing:-.01em;margin-top:2px}
.inspector-close{display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:44px;padding:0;border:1px solid var(--border-strong);border-radius:var(--radius);background:var(--bg);color:var(--text);font-size:18px;line-height:1;cursor:pointer}
.inspector-close:hover{border-color:var(--text)}
.inspector-sub{margin:0 0 8px;font-size:12px;line-height:1.3;font-weight:600;letter-spacing:.02em;color:var(--text-muted)}
.inspector .group + .group{margin-top:12px;padding-top:12px;border-top:1px solid var(--border)}
.inspector .edit-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:0}
.inspector .control{margin-top:8px}
.inspector .edit-grid .control{margin-top:0}
.inspector .control label{font-size:12px}
.inspector input:not([type="range"]),.inspector select,.inspector textarea{min-height:40px;font-size:13px}
.inspector .select-wrap select{padding:8px 40px 8px 10px}
.inspector textarea{min-height:76px}
.inspector .help{font-size:12px;margin-top:8px}
.inspector .swatch{margin-top:10px;font-size:12px}
.canvas-foot{display:flex;align-items:flex-start;justify-content:space-between;gap:8px 18px;flex-wrap:wrap;margin-top:10px}
.canvas-foot .status{margin:0;font-size:13px;line-height:1.4;color:var(--text-muted);min-height:18px}
.canvas-foot .help{margin:0;font-size:12px}
.mix-drawer{position:fixed;inset:0 0 0 auto;z-index:30;width:min(460px,100vw);overflow:auto;padding:18px;background:var(--surface);border-left:1px solid var(--border-strong);box-shadow:-18px 0 42px color-mix(in srgb,var(--text) 20%,transparent)}
.drawer-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:8px}
.drawer-head h2{font-size:20px;line-height:1.25;font-weight:600}
.drawer-lead{margin-bottom:12px;font-size:14px;line-height:1.5;color:var(--text-muted)}
.mix-drawer .panel{margin-bottom:14px;padding:14px;border:1px solid var(--border);border-radius:var(--radius);background:var(--bg)}
.mix-drawer .panel h2{font-size:16px}
.mix-drawer .panel p{font-size:13px}
@media (max-width:1100px){
  .editor-workspace{grid-template-columns:160px minmax(0,1fr) 310px}
}
@media (max-width:900px){
  .editor-top .tabs{order:3;width:100%}
  .editor-workspace{grid-template-columns:minmax(0,1fr)}
  .layers-panel{border-right:0;border-bottom:1px solid var(--border)}
  .layers-panel .quick-select{display:flex;flex-wrap:wrap;gap:5px}
  .layers-panel .quick-btn{flex:1 1 auto;justify-content:center;border-color:var(--border)}
  .layers-hint{padding:0 2px}
  .canvas-stage{height:clamp(460px,calc(100vh - 280px),760px)}
  .inspector{position:static;max-height:none;border-left:0;border-top:1px solid var(--border)}
}
@media (max-width:600px){
  .editor-top .tab,.editor-top .btn{min-height:44px}
  .canvas-toolbar{align-items:flex-start}
  .canvas-stage{height:clamp(420px,68vh,640px);padding:8px}
  .inspector input:not([type="range"]),.inspector select,.inspector textarea,.inspector input[type="range"]{min-height:44px}
  .canvas-foot{flex-direction:column}
}
/* Full-viewport editing workspace */
body[data-board="true"]{background:var(--bg-subtle);padding:clamp(8px,1.4vw,18px);min-height:100vh}
body[data-board="true"] .editor-top{padding:0 0 10px;border-bottom:0}
body[data-board="true"] .editor-top .wrap{max-width:none;padding-inline:0}
body[data-board="true"] .editor-main{max-width:none;padding:0}
body[data-board="true"] .foot{display:none}
body[data-board="true"] .editor-workspace{border:1px solid var(--border);border-radius:var(--radius);overflow:hidden;background:var(--surface)}
.editor-top .tabs{gap:6px;max-width:100%;overflow-x:auto;flex-wrap:nowrap;scrollbar-width:thin}
.editor-top .tab{white-space:nowrap;flex:0 0 auto}
.canvas-links{display:flex;align-items:center;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.canvas-links .open-frame{font-family:inherit;background:transparent;cursor:pointer}
.canvas-links button.open-frame{border:1px solid var(--border-strong);border-radius:var(--radius);padding:0 10px}
.canvas-links button.open-frame[aria-pressed="true"]{background:var(--main);color:var(--on-main);border-color:var(--main);text-decoration:none}
.inspector .site-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.inspector input[type="color"]{min-height:40px;width:100%;padding:3px;border:1px solid var(--border-strong);border-radius:var(--radius);background:var(--bg)}
.site-header-tag{font-size:12px;color:var(--text-muted);overflow-wrap:anywhere}
.site-controls .control{margin-top:8px}
.canvas-stage[data-site-mode="true"]{background:color-mix(in srgb,var(--text) 9%,var(--bg-subtle))}
@media (min-width:901px){
  body[data-board="true"]{height:100vh;height:100dvh;overflow:hidden;display:flex;flex-direction:column;min-height:0}
  body[data-board="true"] .editor-top{flex:0 0 auto}
  body[data-board="true"] #main{flex:1 1 auto;min-height:0;display:flex;width:100%}
  body[data-board="true"] .editor-main{flex:1 1 auto;min-height:0;display:flex;width:100%}
  body[data-board="true"] .editor-workspace{width:100%;height:100%;min-height:0;align-items:stretch;grid-template-columns:196px minmax(0,1fr) clamp(320px,26vw,384px)}
  body[data-board="true"] .layers-panel,body[data-board="true"] .inspector{position:static;height:100%;max-height:none;min-height:0;overflow-y:auto;align-self:stretch}
  body[data-board="true"] .canvas-shell{display:flex;flex-direction:column;min-height:0;min-width:0;padding:12px 14px 8px}
  body[data-board="true"] .canvas-toolbar{flex:0 0 auto;margin-bottom:8px;align-items:center}
  body[data-board="true"] .canvas-toolbar .canvas-title{max-width:none;flex:1 1 260px;min-width:0}
  body[data-board="true"] .canvas-stage{flex:1 1 auto;height:auto;min-height:0;padding:12px}
  body[data-board="true"] .canvas-foot{flex:0 0 auto;margin-top:6px}
  body[data-board="true"] .preview-frame{height:100%}
  body[data-board="true"] .mix-drawer{top:0;bottom:0;height:100vh;height:100dvh}
}
@media (max-width:900px){
  body[data-board="true"] .tabs{overflow-x:auto;flex-wrap:nowrap}
  body[data-board="true"] .editor-workspace{border-radius:var(--radius)}
  .canvas-links{justify-content:flex-start}
}
[hidden]{display:none}
"""

BOARD_JS = r"""
(function(){
  var dataEl = document.getElementById('design-data');
  var data = JSON.parse(dataEl.textContent);
  var baseEl = document.getElementById('base');
  var preview = document.getElementById('preview-frame');
  var stage = document.getElementById('canvas-stage');
  var titleEl = document.getElementById('preview-title');
  var openEl = document.getElementById('open-frame');
  var statusEl = document.getElementById('status');
  var inspector = document.getElementById('inspector');
  var inspectorTitle = document.getElementById('inspector-title');
  var inspectorEmpty = document.getElementById('inspector-empty');
  var hoverBox = document.getElementById('hover-box');
  var hoverLabel = document.getElementById('hover-label');
  var selectBox = document.getElementById('select-box');
  var selectLabel = document.getElementById('select-label');
  var drawer = document.getElementById('mix-drawer');
  var mixToggle = document.getElementById('mix-toggle');
  var fullToggle = document.getElementById('full-toggle');
  var siteToggle = document.getElementById('site-toggle');
  var quickSelectEl = document.querySelector('.quick-select');
  var sideCountEl = document.querySelector('.side-count');
  var quickInitialHTML = quickSelectEl ? quickSelectEl.innerHTML : '';
  var quickInitialCount = sideCountEl ? sideCountEl.textContent : '';
  var canvasHintEl = document.querySelector('.canvas-hint');
  var presetHint = canvasHintEl ? canvasHintEl.textContent : '';
  var siteUrl = document.body.getAttribute('data-site-url') || '';
  var siteMode = false;
  var fullMode = false;
  var siteEl = null;
  var siteOrig = null;
  var siteLayers = [];
  var selected = 'direction-1';
  var version = Date.now();
  var serveMode = location.protocol === 'http:' || location.protocol === 'https:';
  var currentEdit = null;
  var liveTimer = null;
  var previewSeq = 0;
  var designStamp = null;
  var siteStamp = null;
  var EDIT_LABELS = {
    'copy.headline': 'Headline',
    'copy.lead': 'Lead',
    'copy.primary': 'Primary action',
    'copy.secondary': 'Secondary action',
    'artifact': 'Card / form',
    'art': 'Background art',
    'style': 'Canvas style'
  };
  var QUICK_IDS = ['select-headline', 'select-lead', 'select-primary', 'select-secondary', 'select-artifact', 'select-art', 'select-style'];
  var STYLE_IDS = [
    ['headline', 'edit-headline-size', 'size'], ['headline', 'edit-headline-weight', 'weight'],
    ['headline', 'edit-headline-line', 'lineHeight'], ['headline', 'edit-headline-tracking', 'tracking'],
    ['headline', 'edit-headline-tone', 'tone'],
    ['lead', 'edit-lead-size', 'size'], ['lead', 'edit-lead-weight', 'weight'],
    ['lead', 'edit-lead-line', 'lineHeight'], ['lead', 'edit-lead-tone', 'tone'],
    ['primary', 'edit-primary-tone', 'tone'], ['primary', 'edit-primary-bg', 'background'],
    ['primary', 'edit-primary-border-w', 'borderWidth'], ['primary', 'edit-primary-border-c', 'borderColor'],
    ['primary', 'edit-primary-radius', 'radius'], ['primary', 'edit-primary-weight', 'weight'],
    ['secondary', 'edit-secondary-tone', 'tone'], ['secondary', 'edit-secondary-bg', 'background'],
    ['secondary', 'edit-secondary-border-w', 'borderWidth'], ['secondary', 'edit-secondary-border-c', 'borderColor'],
    ['secondary', 'edit-secondary-radius', 'radius'], ['secondary', 'edit-secondary-weight', 'weight'],
    ['artifact', 'edit-artifact-radius', 'radius'], ['artifact', 'edit-artifact-border-w', 'borderWidth'],
    ['artifact', 'edit-artifact-border-c', 'borderColor'], ['artifact', 'edit-artifact-bg', 'background'],
    ['artifact', 'edit-artifact-padding', 'padding']
  ];
  var ELEMENT_VARS = [
    '--el-h1-scale', '--el-h1-weight', '--el-h1-line', '--el-h1-tracking',
    '--el-lead-scale', '--el-lead-weight', '--el-lead-line',
    '--el-primary-radius', '--el-primary-weight', '--el-primary-border-w',
    '--el-secondary-radius', '--el-secondary-weight', '--el-secondary-border-w',
    '--el-card-radius', '--el-card-border-w', '--el-card-pad'
  ];
  var STYLE_VAR_MAP = {
    headline: {size: '--el-h1-scale', weight: '--el-h1-weight', lineHeight: '--el-h1-line', tracking: '--el-h1-tracking'},
    lead: {size: '--el-lead-scale', weight: '--el-lead-weight', lineHeight: '--el-lead-line'},
    primary: {radius: '--el-primary-radius', weight: '--el-primary-weight', borderWidth: '--el-primary-border-w'},
    secondary: {radius: '--el-secondary-radius', weight: '--el-secondary-weight', borderWidth: '--el-secondary-border-w'},
    artifact: {radius: '--el-card-radius', borderWidth: '--el-card-border-w', padding: '--el-card-pad'}
  };
  var STYLE_CLASS_MAP = {
    headline: {tone: 'tone'}, lead: {tone: 'tone'},
    primary: {tone: 'tone', background: 'bg', borderColor: 'border'},
    secondary: {tone: 'tone', background: 'bg', borderColor: 'border'},
    artifact: {background: 'bg', borderColor: 'border'}
  };
  var BORDER_WIDTHS = {'none':'0px','thin':'1px','medium':'2px','thick':'4px'};
  var STYLE_MAP = {
    headline: {
      size: {'sm':'0.88','md':'1','lg':'1.12','xl':'1.26'},
      weight: {'regular':'400','medium':'500','semibold':'600','bold':'700'},
      lineHeight: {'tight':'1.02','normal':'1.1','loose':'1.24'},
      tracking: {'tight':'-.035em','normal':'-.02em','loose':'0em'},
      tone: {muted:'muted', ink:'ink', main:'main'}
    },
    lead: {
      size: {'sm':'0.92','md':'1','lg':'1.12'},
      weight: {'regular':'400','medium':'500','semibold':'600'},
      lineHeight: {'tight':'1.4','normal':'1.55','loose':'1.75'},
      tone: {muted:'muted', ink:'ink', main:'main'}
    },
    primary: {
      tone: {main:'main', ink:'ink', outline:'outline'},
      background: {main:'main', ink:'ink', surface:'surface', tint:'tint', transparent:'transparent'},
      borderWidth: BORDER_WIDTHS,
      borderColor: {main:'main', ink:'ink', muted:'muted', inverse:'inverse', surface:'surface'},
      radius: {'inherit':'var(--radius)','square':'0px','soft':'10px','round':'20px','pill':'999px'},
      weight: {'medium':'500','semibold':'600','bold':'700'}
    },
    secondary: {
      tone: {underline:'underline', outline:'outline', solid:'solid'},
      background: {transparent:'transparent', ink:'ink', surface:'surface', tint:'tint', main:'main'},
      borderWidth: BORDER_WIDTHS,
      borderColor: {main:'main', ink:'ink', muted:'muted', inverse:'inverse', surface:'surface'},
      radius: {'inherit':'var(--radius)','square':'0px','soft':'10px','round':'20px','pill':'999px'},
      weight: {'medium':'500','semibold':'600','bold':'700'}
    },
    artifact: {
      radius: {'inherit':'var(--radius)','square':'0px','soft':'10px','round':'20px'},
      borderWidth: BORDER_WIDTHS,
      borderColor: {main:'main', ink:'ink', muted:'muted', inverse:'inverse'},
      background: {surface:'surface', bg:'bg', 'bg-subtle':'bg-subtle', transparent:'transparent'},
      padding: {compact:'14px', comfortable:'20px', airy:'26px'}
    }
  };

  function axisSelects(){ return Array.prototype.slice.call(document.querySelectorAll('select[data-axis]')); }
  function directionById(id){ for (var i=0;i<data.directions.length;i++){ if(data.directions[i].id===id) return data.directions[i]; } return data.directions[0]; }
  function val(id){ var el=document.getElementById(id); return el ? el.value : ''; }
  function setVal(id, value){ var el=document.getElementById(id); if (el) el.value = value == null ? '' : String(value); }
  function setStatus(text){ if (statusEl) statusEl.textContent = text; }
  function frameDoc(){ try { return preview.contentDocument || (preview.contentWindow && preview.contentWindow.document); } catch(e){ return null; } }
  function updateSwatch(){
    var mainEl = document.getElementById('edit-main');
    var sw = document.getElementById('swatch');
    if (sw && mainEl && /^#[0-9a-fA-F]{6}$/.test(mainEl.value)) sw.style.background = mainEl.value;
  }
  function updateRadiusLabel(){
    var out = document.getElementById('edit-radius-value');
    var range = document.getElementById('edit-radius');
    if (out && range) out.textContent = range.value + 'px';
  }
  function readStyles(){
    var out = {};
    STYLE_IDS.forEach(function(spec){
      var v = val(spec[1]);
      if (!v) return;
      if (!out[spec[0]]) out[spec[0]] = {};
      out[spec[0]][spec[2]] = v;
    });
    return out;
  }
  function readAnswers(){
    var selection = {base: baseEl.value, axes: {}};
    axisSelects().forEach(function(sel){ selection.axes[sel.getAttribute('data-axis')] = sel.value; });
    var radius = Number(val('edit-radius'));
    var edits = {
      copy: {headline: val('edit-headline'), lead: val('edit-lead'), primary: val('edit-primary'), secondary: val('edit-secondary')},
      colour: {
        main: val('edit-main'), mode: val('edit-mode'), tonal: val('edit-tonal') === 'true',
        field: val('edit-field'), accentWeight: val('edit-accent')
      },
      typography: {font: val('edit-font'), display: val('edit-display'), align: val('edit-align')},
      density: val('edit-density'),
      radius_px: isFinite(radius) ? Math.round(radius) : 14,
      styles: readStyles(),
      art: {
        mode: val('edit-art-mode'), scene: val('edit-art-scene'), layout: val('edit-art-layout'),
        asset: val('edit-art-asset'), prompt: val('edit-art-prompt'), focal: val('edit-art-focal'), alt: val('edit-art-alt')
      }
    };
    return {selection: selection, edits: edits};
  }
  function styleVars(styles){
    var vars = {};
    Object.keys(STYLE_VAR_MAP).forEach(function(element){
      var chosen = styles && styles[element] ? styles[element] : {};
      var varNames = STYLE_VAR_MAP[element];
      Object.keys(varNames).forEach(function(prop){
        var selected = chosen[prop];
        if (!selected) return;
        var mapped = STYLE_MAP[element] && STYLE_MAP[element][prop] ? STYLE_MAP[element][prop][selected] : '';
        if (mapped) vars[varNames[prop]] = mapped;
      });
    });
    return vars;
  }
  function applyStyleClasses(doc, styles){
    if (!doc || !doc.body) return;
    Object.keys(STYLE_CLASS_MAP).forEach(function(element){
      var props = STYLE_CLASS_MAP[element];
      Object.keys(props).forEach(function(prop){
        var prefix = props[prop];
        var values = STYLE_MAP[element] && STYLE_MAP[element][prop] ? STYLE_MAP[element][prop] : {};
        Object.keys(values).forEach(function(value){
          doc.body.classList.remove('el-' + element + '-' + prefix + '-' + value);
        });
        var selected = styles && styles[element] ? styles[element][prop] : '';
        if (selected && values[selected]) doc.body.classList.add('el-' + element + '-' + prefix + '-' + selected);
      });
    });
  }
  function swapBodyClass(doc, prefixes, nextName){
    if (!doc || !doc.body) return;
    Array.prototype.slice.call(doc.body.classList).forEach(function(name){
      if (prefixes.some(function(prefix){ return name.indexOf(prefix) === 0; })) doc.body.classList.remove(name);
    });
    if (nextName) doc.body.classList.add(nextName);
  }
  function applyLiveStyles(){
    var doc = frameDoc();
    if (!doc || !doc.documentElement) return;
    var root = doc.documentElement.style;
    var answers = readAnswers();
    var edits = answers.edits;
    var main = edits.colour.main;
    if (/^#[0-9a-fA-F]{6}$/.test(main)) root.setProperty('--main', main);
    root.setProperty('--radius', edits.radius_px + 'px');
    var font = edits.typography.font;
    if (font) {
      var family = '"' + font + '",ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif';
      root.setProperty('--font-sans', family);
      root.setProperty('--font-display', family);
    }
    swapBodyClass(doc, ['field-'], 'field-' + (edits.colour.field || 'bg'));
    swapBodyClass(doc, ['accent-'], 'accent-' + (edits.colour.accentWeight || 'visible'));
    swapBodyClass(doc, ['typo-'], 'typo-' + (edits.typography.display || 'editorial'));
    swapBodyClass(doc, ['typo-align-'], 'typo-align-' + (edits.typography.align || 'left'));
    swapBodyClass(doc, ['density-'], 'density-' + (edits.density || 'comfortable'));
    ELEMENT_VARS.forEach(function(name){ root.removeProperty(name); });
    var vars = styleVars(edits.styles);
    Object.keys(vars).forEach(function(name){ root.setProperty(name, vars[name]); });
    applyStyleClasses(doc, edits.styles);
  }
  function preferredLayout(direction){
    var art = direction.art || {};
    if (art.layout) return art.layout;
    if (art.scene === 'ridge') return 'cover';
    return ((data.task || {}).type === 'landing') ? 'footer' : 'hero';
  }
  function syncControls(id){
    var d = directionById(id);
    var c = d.copy || {};
    var colour = d.colour || {};
    var typo = d.typography || {};
    var art = d.art || {};
    var brief = data.brief || {};
    setVal('edit-headline', c.headline || '');
    setVal('edit-lead', c.lead || '');
    setVal('edit-primary', c.primary || '');
    setVal('edit-secondary', c.secondary || '');
    setVal('edit-main', colour.main || brief.main || '#2563EB');
    setVal('edit-mode', colour.mode || 'system');
    setVal('edit-tonal', colour.tonal ? 'true' : 'false');
    setVal('edit-font', typo.font || brief.font || 'Instrument Sans');
    setVal('edit-density', d.density || 'comfortable');
    setVal('edit-field', colour.field || 'bg');
    setVal('edit-accent', colour.accentWeight || 'visible');
    setVal('edit-display', typo.display || 'editorial');
    setVal('edit-align', typo.align || 'left');
    setVal('edit-art-mode', art.mode || 'none');
    setVal('edit-art-scene', art.scene || 'field');
    setVal('edit-art-layout', preferredLayout(d));
    setVal('edit-art-focal', art.focal || '50% 50%');
    setVal('edit-art-asset', art.asset || '');
    setVal('edit-art-alt', art.alt || '');
    setVal('edit-art-prompt', art.prompt || (brief.art || {}).prompt || '');
    STYLE_IDS.forEach(function(spec){ setVal(spec[1], ''); });
    setVal('edit-radius', '14');
    updateSwatch();
    updateRadiusLabel();
    applyLiveStyles();
  }
  function setFullMode(on){
    fullMode = !!on;
    if (fullToggle) fullToggle.setAttribute('aria-pressed', fullMode ? 'true' : 'false');
  }
  function showDirection(id){
    selected = id;
    Array.prototype.slice.call(document.querySelectorAll('[role="tab"]')).forEach(function(tab){
      var on = tab.getAttribute('data-dir') === id;
      tab.setAttribute('aria-selected', on ? 'true' : 'false');
    });
    var d = directionById(id);
    var n = data.directions.indexOf(d) + 1;
    syncControls(id);
    titleEl.textContent = 'Direction ' + n + ' — ' + d.name;
    openEl.setAttribute('href', 'frames/' + d.id + '.html');
    preview.setAttribute('src', 'frames/' + d.id + '.html?v=' + version);
    setStatus('');
  }
  function downloadJson(obj, name){
    var blob = new Blob([JSON.stringify(obj, null, 2) + '\n'], {type:'application/json'});
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url; a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function(){ URL.revokeObjectURL(url); }, 1000);
  }
  function fallbackOffline(){ setStatus('Preview updates need the local editor server. Export answers.json, then run design_board.py apply.'); }
  function refreshPreview(){
    if (siteMode) return;
    var payload = readAnswers();
    if (!serveMode) { fallbackOffline(); return; }
    var seq = ++previewSeq;
    setStatus('Rendering preview…');
    fetch('/api/preview', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({design:data, answers:payload, mode: fullMode ? 'full' : 'frame'})
    })
      .then(function(r){ return r.json().then(function(j){ return {ok:r.ok, body:j}; }); })
      .then(function(res){
        if (seq !== previewSeq) return;
        if (!res.ok) {
          var msg = (res.body.conflicts || []).map(function(c){ return c.message; }).join(' ');
          setStatus(msg || 'This mix needs a decision before preview.');
          return;
        }
        version = Date.now();
        preview.setAttribute('src', res.body.url + '?v=' + version);
        titleEl.textContent = fullMode ? 'Live mix — full page' : 'Live mix — selected properties';
        openEl.setAttribute('href', res.body.url);
        setStatus('Preview updated. Export answers.json to keep this mix.');
      })
      .catch(function(){ if (seq === previewSeq) fallbackOffline(); });
  }
  function scheduleLiveRefresh(){
    if (!serveMode || siteMode) return;
    if (liveTimer) clearTimeout(liveTimer);
    liveTimer = setTimeout(function(){ liveTimer = null; refreshPreview(); }, 140);
  }
  function elForEdit(edit, doc){
    doc = doc || frameDoc();
    if (!doc) return null;
    if (edit === 'artifact') return doc.querySelector('.artifact');
    if (edit === 'art') return doc.querySelector('[data-edit="art"]') || doc.querySelector('.foot-art') || doc.querySelector('.art');
    if (edit === 'style') return doc.querySelector('[data-edit="style"]') || doc.querySelector('.hero') || doc.body;
    return doc.querySelector('[data-edit="' + edit + '"]');
  }
  function boxFor(el){
    var doc = frameDoc();
    if (!el || !doc || !el.getBoundingClientRect) return null;
    var fr = preview.getBoundingClientRect();
    var sr = stage.getBoundingClientRect();
    var tr = el.getBoundingClientRect();
    if (tr.width < 1 || tr.height < 1) return null;
    var clipL = fr.left - sr.left;
    var clipT = fr.top - sr.top;
    var clipR = clipL + fr.width;
    var clipB = clipT + fr.height;
    var left = clipL + tr.left;
    var top = clipT + tr.top;
    var right = clipL + tr.right;
    var bottom = clipT + tr.bottom;
    return {
      left: left, top: top, right: right, bottom: bottom,
      clipL: clipL, clipT: clipT, clipR: clipR, clipB: clipB,
      visible: right > clipL && left < clipR && bottom > clipT && top < clipB
    };
  }
  function drawBox(boxEl, labelEl, text, rect){
    if (!rect || !rect.visible) { boxEl.hidden = true; return false; }
    var left = Math.max(rect.left, rect.clipL);
    var top = Math.max(rect.top, rect.clipT);
    var right = Math.min(rect.right, rect.clipR);
    var bottom = Math.min(rect.bottom, rect.clipB);
    if (right - left < 1 || bottom - top < 1) { boxEl.hidden = true; return false; }
    boxEl.style.left = left + 'px';
    boxEl.style.top = top + 'px';
    boxEl.style.width = (right - left) + 'px';
    boxEl.style.height = (bottom - top) + 'px';
    labelEl.textContent = text;
    boxEl.classList.toggle('label-inside', (top - rect.clipT) < 32);
    boxEl.hidden = false;
    return true;
  }
  function positionSelection(){
    if (siteMode && currentEdit === 'site') {
      if (!siteEl) { selectBox.hidden = true; return; }
      var siteRect = boxFor(siteEl);
      if (!siteRect || !siteRect.visible) { selectBox.hidden = true; return; }
      drawBox(selectBox, selectLabel, siteTag(siteEl), siteRect);
      return;
    }
    if (!currentEdit) { selectBox.hidden = true; return; }
    var el = elForEdit(currentEdit);
    var rect = boxFor(el);
    if (!rect || !rect.visible) { selectBox.hidden = true; return; }
    drawBox(selectBox, selectLabel, EDIT_LABELS[currentEdit] || currentEdit, rect);
  }
  function setInspectorGroups(edit){
    var isCopy = !!edit && edit.indexOf('copy.') === 0;
    var element = isCopy ? edit.slice(5) : (edit === 'artifact' ? 'artifact' : '');
    Array.prototype.forEach.call(inspector.querySelectorAll('.group'), function(group){
      var name = group.getAttribute('data-group');
      var show = false;
      if (siteMode) {
        show = name === 'site' && edit === 'site';
      } else if (name === 'copy') show = isCopy;
      else if (name === 'art') show = edit === 'art';
      else if (name === 'site') show = false;
      else if (name === 'global') show = true;
      else if (name.indexOf('style-') === 0) show = element === name.slice(6);
      group.hidden = !show;
    });
    Array.prototype.forEach.call(inspector.querySelectorAll('.copy-field'), function(field){
      field.hidden = field.getAttribute('data-copy-field') !== edit;
    });
  }
  function selectEdit(edit, opts){
    opts = opts || {};
    if (!EDIT_LABELS[edit]) return;
    currentEdit = edit;
    stage.setAttribute('data-selected', edit);
    inspectorTitle.textContent = EDIT_LABELS[edit] || edit;
    if (inspectorEmpty) inspectorEmpty.hidden = true;
    setInspectorGroups(edit);
    QUICK_IDS.forEach(function(id){
      var btn = document.getElementById(id);
      if (btn) btn.setAttribute('aria-pressed', btn.getAttribute('data-select') === edit ? 'true' : 'false');
    });
    inspector.hidden = false;
    var el = elForEdit(edit);
    if (!el) {
      selectBox.hidden = true;
      setStatus('No ' + (EDIT_LABELS[edit] || edit).toLowerCase() + ' is rendered in this frame yet. Edit its content or add it, then refresh.');
      return;
    }
    if (opts.scroll && el.scrollIntoView) el.scrollIntoView({block: 'center', inline: 'nearest'});
    positionSelection();
    setTimeout(positionSelection, 60);
  }
  function hideHover(){ hoverBox.hidden = true; }
  function refreshLayerAvailability(){
    if (!quickSelectEl) return;
    var visible = 0;
    Array.prototype.forEach.call(quickSelectEl.querySelectorAll('button[data-select]'), function(btn){
      var present = !!elForEdit(btn.getAttribute('data-select'));
      btn.hidden = !present;
      if (present) visible++;
    });
    if (sideCountEl) sideCountEl.textContent = String(visible);
  }
  function bindFrame(){
    var doc = frameDoc();
    if (!doc || doc.__boardBound) return;
    doc.__boardBound = true;
    doc.addEventListener('mousemove', function(e){
      var t = e.target;
      var el = t && t.closest ? t.closest('[data-edit]') : null;
      if (!el || !doc.contains(el)) { hideHover(); return; }
      var edit = el.getAttribute('data-edit');
      if (edit === currentEdit) { hideHover(); return; }
      drawBox(hoverBox, hoverLabel, EDIT_LABELS[edit] || edit, boxFor(el));
    });
    doc.addEventListener('mouseleave', hideHover);
    doc.addEventListener('click', function(e){
      var t = e.target;
      var el = t && t.closest ? t.closest('[data-edit]') : null;
      if (!el) return;
      var edit = el.getAttribute('data-edit');
      if (!EDIT_LABELS[edit]) return;
      e.preventDefault();
      e.stopPropagation();
      selectEdit(edit);
    }, true);
    doc.addEventListener('scroll', function(){
      if (currentEdit) positionSelection();
      else hideHover();
    }, true);
    if (preview.contentWindow) {
      preview.contentWindow.addEventListener('scroll', function(){ if (currentEdit) positionSelection(); }, true);
      preview.contentWindow.addEventListener('resize', function(){ if (currentEdit) positionSelection(); });
    }
  }
  function siteTag(el){
    if (!el || !el.tagName) return '';
    var tag = el.tagName.toLowerCase();
    var text = '';
    if (tag === 'input' || tag === 'textarea' || tag === 'select') text = el.getAttribute('placeholder') || el.getAttribute('aria-label') || el.getAttribute('name') || '';
    else if (tag === 'img') text = el.getAttribute('alt') || '';
    else text = el.getAttribute('aria-label') || el.textContent || '';
    text = text.replace(/\s+/g, ' ').trim();
    return tag + (text ? ': ' + (text.length > 38 ? text.slice(0, 38) + '…' : text) : '');
  }
  function closestSiteTarget(node, doc){
    if (!node || !node.closest || !doc) return null;
    var el = node.closest('h1,h2,h3,h4,h5,h6,p,a,button,label,input,textarea,select,img,figure,blockquote,li');
    if (!el) el = node.closest('section,article,header,footer,nav,main');
    if (!el || el === doc.body || el === doc.documentElement) return null;
    if (el.closest('.skip')) return null;
    if (el.closest('[aria-hidden="true"]') && el.tagName !== 'IMG') return null;
    var r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return null;
    return el;
  }
  function rgbToHex(value){
    var s = String(value || '').trim();
    if (/^#[0-9a-fA-F]{6}$/.test(s)) return s;
    var m = s.match(/rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)(?:[,\s/]+([\d.]+))?/i);
    if (!m) return '';
    if (m[4] !== undefined && Number(m[4]) === 0) return '';
    function h2(x){ return ('0' + Number(x).toString(16)).slice(-2); }
    return '#' + h2(m[1]) + h2(m[2]) + h2(m[3]);
  }
  function clampNum(value, lo, hi){ return Math.max(lo, Math.min(hi, isFinite(value) ? value : lo)); }
  function nearestWeight(value){
    var raw = String(value || '').toLowerCase();
    var n = raw === 'bold' ? 700 : raw === 'normal' ? 400 : parseFloat(raw);
    if (!isFinite(n)) n = 400;
    var opts = [300, 400, 500, 600, 700, 800];
    var best = opts[0];
    opts.forEach(function(x){ if (Math.abs(x - n) < Math.abs(best - n)) best = x; });
    return String(best);
  }
  function updateSiteOutputs(){
    var pairs = [['site-size', 'site-size-value', 'px'], ['site-border-width', 'site-border-width-value', 'px'], ['site-radius', 'site-radius-value', 'px'], ['site-padding', 'site-padding-value', 'px']];
    pairs.forEach(function(pair){
      var input = document.getElementById(pair[0]);
      var out = document.getElementById(pair[1]);
      if (input && out) out.textContent = input.value + pair[2];
    });
  }
  function scanSiteLayers(doc){
    if (!quickSelectEl) return;
    var selector = 'h1,h2,h3,h4,p,a,button,label,img,figure,blockquote,li,section';
    var found = Array.prototype.slice.call(doc.querySelectorAll(selector)).filter(function(el){
      if (el.closest('.skip')) return false;
      if (el.closest('[aria-hidden="true"]') && el.tagName !== 'IMG') return false;
      var r = el.getBoundingClientRect();
      return r.width >= 2 && r.height >= 2;
    });
    var priority = {H1:0,H2:1,H3:2,H4:3,P:4,BLOCKQUOTE:5,BUTTON:6,A:7,LABEL:8,IMG:9,LI:10,FIGURE:11,SECTION:12};
    found.sort(function(a, b){
      var pa = priority[a.tagName] == null ? 20 : priority[a.tagName];
      var pb = priority[b.tagName] == null ? 20 : priority[b.tagName];
      if (pa !== pb) return pa - pb;
      return a.compareDocumentPosition(b) & 4 ? -1 : 1;
    });
    siteLayers = found.slice(0, 28);
    quickSelectEl.innerHTML = '';
    if (!siteLayers.length) {
      quickSelectEl.innerHTML = '<p class="layers-hint">No editable text, links or controls found on this site.</p>';
      if (sideCountEl) sideCountEl.textContent = '0';
      return;
    }
    siteLayers.forEach(function(el, idx){
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'quick-btn';
      btn.id = 'site-layer-' + idx;
      btn.setAttribute('data-site-index', String(idx));
      btn.setAttribute('aria-pressed', 'false');
      btn.textContent = siteTag(el);
      quickSelectEl.appendChild(btn);
    });
    if (sideCountEl) sideCountEl.textContent = String(siteLayers.length);
  }
  function populateSiteControls(el){
    var win = preview.contentWindow;
    var doc = frameDoc();
    if (!el || !win || !doc) return;
    var cs = win.getComputedStyle(el);
    var nameEl = document.getElementById('site-element-name');
    if (nameEl) nameEl.textContent = siteTag(el);
    var hasText = el.children.length === 0 && (el.textContent || '').trim().length > 0;
    var contentWrap = document.getElementById('site-content-wrap');
    if (contentWrap) contentWrap.hidden = !hasText;
    if (hasText) setVal('site-content', el.textContent.trim());
    function px(v, def){ var n = parseFloat(v); return isFinite(n) ? Math.round(n) : def; }
    setVal('site-size', clampNum(px(cs.fontSize, 16), 10, 96));
    setVal('site-weight', nearestWeight(cs.fontWeight));
    var fg = rgbToHex(cs.color) || rgbToHex('rgb(17, 17, 17)');
    setVal('site-color', fg);
    var bg = rgbToHex(cs.backgroundColor);
    setVal('site-bg-mode', bg ? 'color' : '');
    setVal('site-bg-color', bg || rgbToHex('rgb(255, 255, 255)'));
    setVal('site-border-width', clampNum(px(cs.borderTopWidth, 0), 0, 8));
    setVal('site-border-color', rgbToHex(cs.borderTopColor) || fg);
    setVal('site-radius', clampNum(px(cs.borderTopLeftRadius, 0), 0, 48));
    setVal('site-padding', clampNum(px(cs.paddingTop, 0), 0, 48));
    updateSiteOutputs();
  }
  function applySiteControl(el){
    if (!siteEl) return;
    var id = el.id;
    if (id === 'site-content') {
      if (siteEl.children.length === 0) siteEl.textContent = el.value;
    } else if (id === 'site-size') {
      siteEl.style.fontSize = el.value + 'px';
      updateSiteOutputs();
    } else if (id === 'site-weight') {
      siteEl.style.fontWeight = el.value;
    } else if (id === 'site-color') {
      siteEl.style.color = el.value;
    } else if (id === 'site-bg-mode') {
      if (el.value === '') siteEl.style.backgroundColor = '';
      else if (el.value === 'transparent') siteEl.style.backgroundColor = 'transparent';
      else siteEl.style.backgroundColor = val('site-bg-color') || rgbToHex('rgb(255, 255, 255)');
    } else if (id === 'site-bg-color') {
      if (val('site-bg-mode') === 'color') siteEl.style.backgroundColor = el.value;
    } else if (id === 'site-border-width') {
      var w = Number(el.value) || 0;
      siteEl.style.borderWidth = w + 'px';
      siteEl.style.borderStyle = w > 0 ? 'solid' : 'none';
      if (w > 0) siteEl.style.borderColor = val('site-border-color') || rgbToHex('rgb(0, 0, 0)');
      updateSiteOutputs();
    } else if (id === 'site-border-color') {
      siteEl.style.borderColor = el.value;
    } else if (id === 'site-radius') {
      siteEl.style.borderRadius = el.value + 'px';
      updateSiteOutputs();
    } else if (id === 'site-padding') {
      siteEl.style.padding = el.value + 'px';
      updateSiteOutputs();
    }
    positionSelection();
    setStatus('Site edit applied. Export edited HTML to keep it.');
  }
  function selectSiteElement(target, opts){
    opts = opts || {};
    var el = typeof target === 'number' ? siteLayers[target] : target;
    if (!el) return;
    if (el !== siteEl) {
      siteEl = el;
      siteOrig = {html: el.innerHTML, style: el.getAttribute('style') || ''};
    }
    currentEdit = 'site';
    stage.setAttribute('data-selected', 'site');
    inspectorTitle.textContent = 'Real site: ' + siteTag(el).split(': ')[0];
    if (inspectorEmpty) inspectorEmpty.hidden = true;
    setInspectorGroups('site');
    populateSiteControls(el);
    var idx = siteLayers.indexOf(el);
    Array.prototype.forEach.call(quickSelectEl.querySelectorAll('[data-site-index]'), function(btn){
      btn.setAttribute('aria-pressed', Number(btn.getAttribute('data-site-index')) === idx ? 'true' : 'false');
    });
    if (opts.scroll && el.scrollIntoView) el.scrollIntoView({block: 'center', inline: 'nearest'});
    positionSelection();
    setTimeout(positionSelection, 80);
  }
  function bindSiteFrame(doc){
    if (!doc || doc.__siteBound) return;
    doc.__siteBound = true;
    doc.addEventListener('mousemove', function(e){
      var el = closestSiteTarget(e.target, doc);
      if (!el || el === siteEl) { hideHover(); return; }
      drawBox(hoverBox, hoverLabel, siteTag(el), boxFor(el));
    });
    doc.addEventListener('mouseleave', hideHover);
    doc.addEventListener('click', function(e){
      var el = closestSiteTarget(e.target, doc);
      if (!el) return;
      e.preventDefault();
      e.stopPropagation();
      selectSiteElement(el);
    }, true);
    doc.addEventListener('scroll', function(){
      if (currentEdit === 'site') positionSelection();
      else hideHover();
    }, true);
    if (preview.contentWindow) {
      preview.contentWindow.addEventListener('scroll', function(){ if (currentEdit === 'site') positionSelection(); }, true);
      preview.contentWindow.addEventListener('resize', function(){ if (currentEdit === 'site') positionSelection(); });
    }
  }
  function onSiteFrameLoad(){
    var doc = frameDoc();
    if (!doc) {
      setStatus('The live site could not be read; serve it from the same local origin.');
      return;
    }
    bindSiteFrame(doc);
    scanSiteLayers(doc);
    setStatus('Live site ready. Click an element or pick a layer to edit.');
  }
  function enterSiteMode(){
    if (!siteUrl || siteMode) return;
    siteMode = true;
    currentEdit = null;
    siteEl = null;
    siteOrig = null;
    siteLayers = [];
    setFullMode(false);
    if (siteToggle) siteToggle.setAttribute('aria-pressed', 'true');
    stage.setAttribute('data-site-mode', 'true');
    stage.setAttribute('data-selected', '');
    selectBox.hidden = true;
    hoverBox.hidden = true;
    Array.prototype.forEach.call(document.querySelectorAll('[role="tab"]'), function(tab){ tab.setAttribute('aria-selected', 'false'); });
    titleEl.textContent = 'Live site — real page preview';
    openEl.setAttribute('href', siteUrl);
    openEl.textContent = 'Open live site';
    if (canvasHintEl) canvasHintEl.textContent = 'Click any element on the live site to edit its text, border and appearance. Changes apply instantly.';
    inspectorTitle.textContent = 'Real site';
    setInspectorGroups(null);
    if (inspectorEmpty) {
      inspectorEmpty.hidden = false;
      inspectorEmpty.textContent = 'Select any text, link, button or block on the live site preview. Use Layers to pick elements without clicking inside the frame.';
    }
    QUICK_IDS.forEach(function(id){ var btn = document.getElementById(id); if (btn) btn.setAttribute('aria-pressed', 'false'); });
    if (quickSelectEl) quickSelectEl.innerHTML = '<p class="layers-hint">Loading live site…</p>';
    if (sideCountEl) sideCountEl.textContent = '…';
    version = Date.now();
    preview.setAttribute('src', siteUrl + '?v=' + version);
    setStatus('Loading live site in the canvas…');
  }
  function exitSiteMode(){
    if (!siteMode) return;
    siteMode = false;
    siteEl = null;
    siteOrig = null;
    siteLayers = [];
    currentEdit = null;
    if (siteToggle) siteToggle.setAttribute('aria-pressed', 'false');
    stage.removeAttribute('data-site-mode');
    stage.setAttribute('data-selected', '');
    selectBox.hidden = true;
    hoverBox.hidden = true;
    if (quickSelectEl) quickSelectEl.innerHTML = quickInitialHTML;
    if (sideCountEl) sideCountEl.textContent = quickInitialCount;
    if (canvasHintEl) canvasHintEl.textContent = presetHint;
    openEl.textContent = 'Open full-size frame';
    inspectorTitle.textContent = 'Canvas';
    if (inspectorEmpty) {
      inspectorEmpty.hidden = false;
      inspectorEmpty.textContent = 'Select a layer or click any component on the canvas to edit its content and style. Global variables below always apply to the whole page.';
    }
    setInspectorGroups(null);
    QUICK_IDS.forEach(function(id){ var btn = document.getElementById(id); if (btn) btn.setAttribute('aria-pressed', 'false'); });
    setFullMode(false);
  }
  function exportSiteHtml(){
    var doc = frameDoc();
    if (!doc) { setStatus('Live site is not loaded yet.'); return; }
    var htmlOut = '<!doctype html>\n' + doc.documentElement.outerHTML + '\n';
    var blob = new Blob([htmlOut], {type: 'text/html'});
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = 'site-edited.html';
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function(){ URL.revokeObjectURL(url); }, 1000);
    setStatus('Edited site HTML downloaded.');
  }
  function onFrameLoad(){
    hideHover();
    if (siteMode) { onSiteFrameLoad(); return; }
    bindFrame();
    applyLiveStyles();
    refreshLayerAvailability();
    if (currentEdit) {
      var el = elForEdit(currentEdit);
      if (el) selectEdit(currentEdit, {scroll: false});
      else selectBox.hidden = true;
    }
  }
  function applyLiveCopy(el){
    var map = {'edit-headline': 'copy.headline', 'edit-lead': 'copy.lead', 'edit-primary': 'copy.primary', 'edit-secondary': 'copy.secondary'};
    var edit = map[el.id];
    if (!edit) return;
    var doc = frameDoc();
    var target = doc ? doc.querySelector('[data-edit="' + edit + '"]') : null;
    if (target) {
      target.textContent = el.value;
      positionSelection();
    }
  }
  function pollState(){
    if (!serveMode || document.hidden) return;
    fetch('/api/state', {cache: 'no-store'})
      .then(function(r){ return r.json(); })
      .then(function(s){
        if (!s.ok) {
          if (s.error) setStatus('design.json: ' + s.error);
          return;
        }
        if (designStamp === null) {
          designStamp = s.design_mtime;
          siteStamp = s.site_mtime || null;
          return;
        }
        if (s.design_mtime !== designStamp) {
          designStamp = s.design_mtime;
          setStatus('design.json changed — reloading editor…');
          location.reload();
          return;
        }
        if (siteMode && s.site_mtime && s.site_mtime !== siteStamp) {
          siteStamp = s.site_mtime;
          version = Date.now();
          preview.setAttribute('src', siteUrl + '?v=' + version);
          setStatus('Live site changed — hot reloaded.');
        }
      })
      .catch(function(){});
  }
  baseEl.addEventListener('change', function(){
    axisSelects().forEach(function(sel){ sel.value = baseEl.value; });
    if (siteMode) exitSiteMode();
    showDirection(baseEl.value);
    refreshPreview();
  });
  axisSelects().forEach(function(sel){
    sel.addEventListener('change', function(){
      if (siteMode) { exitSiteMode(); showDirection(baseEl.value); }
      refreshPreview();
    });
  });
  Array.prototype.slice.call(document.querySelectorAll('[role="tab"]')).forEach(function(tab){
    tab.addEventListener('click', function(){
      var id = tab.getAttribute('data-dir');
      if (siteMode) exitSiteMode();
      baseEl.value = id;
      axisSelects().forEach(function(sel){ sel.value = id; });
      showDirection(id);
    });
  });
  document.getElementById('export-btn').addEventListener('click', function(){
    if (siteMode) { exportSiteHtml(); return; }
    downloadJson(readAnswers(), 'answers.json');
    setStatus('answers.json downloaded. Run design_board.py apply design.json --answers answers.json --out <folder>.');
  });
  document.getElementById('refresh-btn').addEventListener('click', function(){
    if (siteMode) {
      version = Date.now();
      preview.setAttribute('src', siteUrl + '?v=' + version);
      setStatus('Reloading live site…');
      return;
    }
    refreshPreview();
  });
  if (siteUrl && siteToggle) siteToggle.hidden = false;
  if (siteToggle) siteToggle.addEventListener('click', function(){
    if (!siteUrl) return;
    if (siteMode) {
      exitSiteMode();
      showDirection(baseEl.value);
    } else {
      enterSiteMode();
    }
  });
  if (fullToggle) fullToggle.addEventListener('click', function(){
    if (siteMode) {
      exitSiteMode();
      showDirection(baseEl.value);
    }
    setFullMode(!fullMode);
    if (serveMode) refreshPreview();
    else setStatus('Full page preview needs the local editor server.');
  });
  if (quickSelectEl) quickSelectEl.addEventListener('click', function(e){
    var btn = e.target.closest ? e.target.closest('button') : null;
    if (!btn) return;
    if (btn.hasAttribute('data-site-index')) {
      selectSiteElement(Number(btn.getAttribute('data-site-index')), {scroll: true});
    } else if (btn.hasAttribute('data-select')) {
      selectEdit(btn.getAttribute('data-select'), {scroll: true});
    }
  });
  document.getElementById('site-reset').addEventListener('click', function(){
    if (!siteEl || !siteOrig) return;
    if (siteOrig.style) siteEl.setAttribute('style', siteOrig.style);
    else siteEl.removeAttribute('style');
    siteEl.innerHTML = siteOrig.html;
    populateSiteControls(siteEl);
    positionSelection();
    setStatus('Element reset.');
  });
  document.getElementById('inspector-close').addEventListener('click', function(){
    currentEdit = null;
    if (siteMode) {
      siteEl = null;
      siteOrig = null;
      stage.setAttribute('data-selected', '');
      selectBox.hidden = true;
      hoverBox.hidden = true;
      inspectorTitle.textContent = 'Real site';
      if (inspectorEmpty) inspectorEmpty.hidden = false;
      setInspectorGroups(null);
      Array.prototype.forEach.call(quickSelectEl.querySelectorAll('[data-site-index]'), function(btn){ btn.setAttribute('aria-pressed', 'false'); });
      return;
    }
    stage.setAttribute('data-selected', '');
    selectBox.hidden = true;
    hoverBox.hidden = true;
    inspectorTitle.textContent = 'Canvas';
    if (inspectorEmpty) inspectorEmpty.hidden = false;
    setInspectorGroups(null);
    QUICK_IDS.forEach(function(id){
      var btn = document.getElementById(id);
      if (btn) btn.setAttribute('aria-pressed', 'false');
    });
  });
  mixToggle.addEventListener('click', function(){
    drawer.hidden = !drawer.hidden;
    mixToggle.setAttribute('aria-expanded', drawer.hidden ? 'false' : 'true');
  });
  document.getElementById('mix-close').addEventListener('click', function(){
    drawer.hidden = true;
    mixToggle.setAttribute('aria-expanded', 'false');
  });
  document.addEventListener('input', function(e){
    var el = e.target;
    if (!el) return;
    if (el.classList && el.classList.contains('site-control')) { applySiteControl(el); return; }
    if (el.id === 'edit-main') updateSwatch();
    if (el.id === 'edit-radius') updateRadiusLabel();
    if (el.closest && el.closest('#inspector')) applyLiveStyles();
    if (['edit-headline', 'edit-lead', 'edit-primary', 'edit-secondary'].indexOf(el.id) >= 0) applyLiveCopy(el);
    if (el.closest && (el.closest('#inspector') || el.closest('#answers-form'))) scheduleLiveRefresh();
  });
  document.addEventListener('change', function(e){
    var el = e.target;
    if (!el) return;
    if (el.classList && el.classList.contains('site-control')) { applySiteControl(el); return; }
    if (el.id === 'base' || el.hasAttribute('data-axis')) return;
    if (!el.closest || (!el.closest('#inspector') && !el.closest('#answers-form'))) return;
    updateSwatch();
    updateRadiusLabel();
    if (siteMode) return;
    applyLiveStyles();
    if (serveMode) {
      if (liveTimer) { clearTimeout(liveTimer); liveTimer = null; }
      refreshPreview();
    }
  });
  preview.addEventListener('load', onFrameLoad);
  window.addEventListener('resize', function(){ if (currentEdit) positionSelection(); });
  setInterval(pollState, 900);
  updateSwatch();
  showDirection('direction-1');
  setTimeout(onFrameLoad, 80);
})();
"""


def _select_html(id_name, options, selected, data_axis=None, label=None):
    attrs = f' id="{esc(id_name)}" name="{esc(id_name)}"'
    if data_axis:
        attrs += f' data-axis="{esc(data_axis)}"'
    opts = []
    for value, text in options:
        sel = " selected" if value == selected else ""
        opts.append(f'<option value="{esc(value)}"{sel}>{esc(text)}</option>')
    chev = '<span class="chev" aria-hidden="true"><svg viewBox="0 0 16 16" focusable="false"><path d="M3.5 6l4.5 4.5L12.5 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg></span>'
    return f'<span class="select-wrap"><select{attrs}>' + "".join(opts) + "</select>" + chev + "</span>"


def render_board(design):
    brief = design.get("brief") or {}
    directions = design.get("directions") or []
    questions = design.get("questions") if isinstance(design.get("questions"), list) else compare_directions(design)
    palette = build_palette(str(brief.get("main", "#2563EB")))
    css = palette_css(palette) + "\n:root{--font-sans:ui-sans-serif,system-ui,-apple-system,\"Segoe UI\",Roboto,sans-serif;--radius:14px}\n" + BOARD_CSS
    first = directions[0] if directions else {}
    dir_options = [(d["id"], f"Direction {i + 1} — {d['name']}") for i, d in enumerate(directions)]

    def axis_options(axis, current):
        out = []
        for d in directions:
            out.append((d["id"], f"Direction {directions.index(d) + 1} — {axis_value_label(axis, d.get(axis), design)}"))
        return out

    tabs = []
    for i, d in enumerate(directions):
        tabs.append(
            f'<button type="button" role="tab" class="tab" data-dir="{esc(d["id"])}" '
            f'aria-selected="{"true" if i == 0 else "false"}" aria-controls="preview-frame">{i + 1}. {esc(d["name"])}</button>'
        )
    compare_rows = []
    for axis in design.get("axes", AXES):
        vals = []
        for i, d in enumerate(directions):
            vals.append(
                f'<li><b>Direction {i + 1}</b><span>{esc(axis_value_label(axis, d.get(axis), design))}</span></li>'
            )
        compare_rows.append(
            f'<div class="compare-row"><h3>{esc(AXIS_LABELS.get(axis, axis))}</h3><ul class="compare-values">'
            + "".join(vals) + "</ul></div>"
        )

    q_html = []
    q_by_axis = {q.get("axis"): q for q in questions if isinstance(q, dict)}
    for axis in design.get("axes", AXES):
        q = q_by_axis.get(axis)
        title = AXIS_LABELS.get(axis, axis)
        if q:
            opts = q.get("options") or []
            rec = opts[q.get("recommended", 0)] if opts else None
            rec_text = ""
            if rec:
                rec_from = ", ".join("Direction " + str(next((i + 1 for i, d in enumerate(directions) if d["id"] == did), did)) for did in rec.get("from", []))
                rec_text = f'<p class="question-rec"><b>Recommended:</b> {esc(rec.get("label", ""))} ({esc(rec_from)})</p>'
            prompt = f'<p class="question-prompt">{esc(q.get("prompt", ""))}</p>'
            q_head = f'<h3>{esc(q.get("number", 0))}. {esc(title)}</h3>'
        else:
            prompt = '<p class="question-prompt">All five agree on this axis; choose a source only if you want to override the base.</p>'
            rec_text = ""
            q_head = f"<h3>{esc(title)}</h3>"
        q_html.append(
            f'<div class="question" data-question-axis="{esc(axis)}">{q_head}{prompt}{rec_text}'
            f'<div class="control"><label for="axis-{esc(axis)}">{esc(title)} source</label>'
            + _select_html(f"axis-{axis}", axis_options(axis, first.get("id", "direction-1")), first.get("id", "direction-1"), data_axis=axis)
            + "</div></div>"
        )

    base_control = (
        '<div class="control"><label for="base">Base direction</label>'
        + _select_html("base", dir_options, first.get("id", "direction-1")) + "</div>"
    )

    copy_initial = copy.deepcopy(first.get("copy") or {})
    colour_initial = copy.deepcopy(first.get("colour") or {})
    typo_initial = copy.deepcopy(first.get("typography") or {})
    art_initial = copy.deepcopy(first.get("art") or {})
    main = str(colour_initial.get("main") or brief.get("main") or "#2563EB")
    mode = str(colour_initial.get("mode") or brief.get("mode") or "system")
    font = str(typo_initial.get("font") or brief.get("font") or DEFAULT_FONTS[0])
    density = str(first.get("density") or "comfortable")
    def options_map(mapping, selected):
        return [(key, label) for key, label in mapping.items() if key != "none" or True]
    font_options = [(k, k) for k in FONT_FAMILIES]
    mode_options = [("system", "System (light and dark)"), ("light", "Light"), ("dark", "Dark")]
    density_options = [(k, v) for k, v in DENSITIES.items()]
    tonal_options = [("false", "Full palette (golden-angle accent)"), ("true", "Tonal palette (same hue, no rotation)")]
    art_mode_options = [("none", "No backdrop"), ("scene", "Deterministic SVG scene"), ("image", "Local image asset"), ("generate", "Generate prompt, SVG fallback until the asset arrives")]
    field_options = [(k, v) for k, v in FIELDS.items()]
    accent_options = [(k, v) for k, v in ACCENT_WEIGHTS.items()]
    display_options = [(k, v) for k, v in DISPLAY_STYLES.items()]
    align_options = [("left", "Left aligned"), ("center", "Centered")]

    def text_control(label, id_name, value, required=False, textarea=False, attrs=""):
        val = esc(value or "")
        inp = (f'<textarea id="{id_name}" name="{id_name}" {attrs}>{val}</textarea>' if textarea
               else f'<input id="{id_name}" name="{id_name}" type="text" value="{val}" {attrs}>')
        return f'<div class="control"><label for="{id_name}">{esc(label)}</label>{inp}</div>'

    def select_control(label, id_name, options, selected):
        return f'<div class="control"><label for="{id_name}">{esc(label)}</label>' + _select_html(id_name, options, selected) + '</div>'

    scene_labels = {
        "field": "Field / rider horizon",
        "dunes": "Dunes / lone walker",
        "ridge": "Ridge / alpine night",
        "riders": "Riders / sunburst",
        "ice": "Ice / penguins",
        "botanical": "Legacy botanical",
        "horizon": "Legacy horizon",
        "clouds": "Legacy clouds",
        "arch": "Legacy arch",
        "lantern": "Legacy lantern",
    }
    scene_names = ["field", "dunes", "ridge", "riders", "ice"]
    if art_initial.get("scene") in SCENES and art_initial.get("scene") not in scene_names:
        scene_names.append(art_initial["scene"])
    scene_options = [(k, scene_labels.get(k, str(k).capitalize())) for k in scene_names]
    layout_options = [
        ("footer", "Full-bleed footer landscape"),
        ("cover", "Full-bleed cover backdrop"),
        ("hero", "Contained hero plate"),
    ]
    scene_current = art_initial.get("scene") if art_initial.get("scene") in SCENES else "field"
    if art_initial.get("layout") in ART_LAYOUTS:
        layout_current = art_initial["layout"]
    elif scene_current == "ridge":
        layout_current = "cover"
    elif (design.get("task") or {}).get("type") == "landing":
        layout_current = "footer"
    else:
        layout_current = "hero"

    def auto_options(options):
        return [("", "Auto")] + options

    copy_group = (
        '<div class="group" data-group="copy" hidden>'
        '<p class="inspector-sub">Content</p>'
        '<div class="copy-field" data-copy-field="copy.headline">'
        + text_control("Headline", "edit-headline", copy_initial.get("headline", "")) + '</div>'
        '<div class="copy-field" data-copy-field="copy.lead">'
        + text_control("Lead", "edit-lead", copy_initial.get("lead", ""), textarea=True) + '</div>'
        '<div class="copy-field" data-copy-field="copy.primary">'
        + text_control("Primary label", "edit-primary", copy_initial.get("primary", "")) + '</div>'
        '<div class="copy-field" data-copy-field="copy.secondary">'
        + text_control("Secondary label", "edit-secondary", copy_initial.get("secondary", "")) + '</div>'
        '</div>'
    )
    art_group = (
        '<div class="group" data-group="art" hidden>'
        '<p class="inspector-sub">Background art</p>'
        '<div class="edit-grid">'
        + select_control("Art mode", "edit-art-mode", art_mode_options, str(art_initial.get("mode") or "none"))
        + select_control("Scene", "edit-art-scene", scene_options, scene_current)
        + select_control("Placement", "edit-art-layout", layout_options, layout_current)
        + text_control("Focal crop", "edit-art-focal", art_initial.get("focal") or "50% 50%", attrs='pattern="\\d{1,3}% \\d{1,3}%"')
        + text_control("Local asset path", "edit-art-asset", art_initial.get("asset") or "")
        + text_control("Alt text", "edit-art-alt", art_initial.get("alt") or "")
        + '</div>'
        + text_control("Generation prompt", "edit-art-prompt", art_initial.get("prompt") or (brief.get("art") or {}).get("prompt") or "", textarea=True)
        + '<p class="help">Asset paths stay local; scenes are deterministic SVG fallbacks.</p>'
        '</div>'
    )
    radius_style_options = [
        ("", "Match global radius"),
        ("square", "Square (0px)"),
        ("soft", "Soft (10px)"),
        ("round", "Round (20px)"),
        ("pill", "Pill (999px)"),
    ]
    card_radius_options = [
        ("", "Match global radius"),
        ("square", "Square (0px)"),
        ("soft", "Soft (10px)"),
        ("round", "Round (20px)"),
    ]
    border_width_options = [
        ("", "Auto"),
        ("none", "None (0px)"),
        ("thin", "Thin (1px)"),
        ("medium", "Medium (2px)"),
        ("thick", "Thick (4px)"),
    ]
    border_color_options = [
        ("", "Auto"),
        ("main", "Main colour"),
        ("ink", "Ink"),
        ("muted", "Muted line"),
        ("inverse", "Inverse"),
        ("surface", "Surface"),
    ]
    action_bg_options = [
        ("", "Auto"),
        ("main", "Main colour"),
        ("ink", "Ink"),
        ("surface", "Surface"),
        ("tint", "Light brand tint"),
        ("transparent", "Transparent"),
    ]
    card_border_color_options = [
        ("", "Auto"),
        ("main", "Main colour"),
        ("ink", "Ink"),
        ("muted", "Muted line"),
        ("inverse", "Inverse"),
    ]
    card_bg_options = [
        ("", "Auto"),
        ("surface", "Surface"),
        ("bg", "Page ground"),
        ("bg-subtle", "Quiet ground"),
        ("transparent", "Transparent"),
    ]
    headline_style = (
        '<div class="group" data-group="style-headline" hidden>'
        '<p class="inspector-sub">Headline appearance</p>'
        '<div class="edit-grid">'
        + select_control("Size", "edit-headline-size", auto_options([("sm", "Small"), ("md", "Medium"), ("lg", "Large"), ("xl", "Display")]), "")
        + select_control("Weight", "edit-headline-weight", auto_options([("regular", "Regular"), ("medium", "Medium"), ("semibold", "Semibold"), ("bold", "Bold")]), "")
        + select_control("Line height", "edit-headline-line", auto_options([("tight", "Tight"), ("normal", "Normal"), ("loose", "Loose")]), "")
        + select_control("Tracking", "edit-headline-tracking", auto_options([("tight", "Tight"), ("normal", "Normal"), ("loose", "Loose")]), "")
        + select_control("Text tone", "edit-headline-tone", auto_options([("ink", "Ink"), ("muted", "Muted"), ("main", "Accent")]), "")
        + '</div>'
        '</div>'
    )
    lead_style = (
        '<div class="group" data-group="style-lead" hidden>'
        '<p class="inspector-sub">Lead appearance</p>'
        '<div class="edit-grid">'
        + select_control("Size", "edit-lead-size", auto_options([("sm", "Small"), ("md", "Medium"), ("lg", "Large")]), "")
        + select_control("Weight", "edit-lead-weight", auto_options([("regular", "Regular"), ("medium", "Medium"), ("semibold", "Semibold")]), "")
        + select_control("Line height", "edit-lead-line", auto_options([("tight", "Tight"), ("normal", "Normal"), ("loose", "Loose")]), "")
        + select_control("Text tone", "edit-lead-tone", auto_options([("muted", "Muted"), ("ink", "Ink"), ("main", "Accent")]), "")
        + '</div>'
        '</div>'
    )
    primary_style = (
        '<div class="group" data-group="style-primary" hidden>'
        '<p class="inspector-sub">Primary action appearance</p>'
        '<div class="edit-grid">'
        + select_control("Tone", "edit-primary-tone", auto_options([("main", "Main colour"), ("ink", "Ink"), ("outline", "Outline")]), "")
        + select_control("Background", "edit-primary-bg", action_bg_options, "")
        + select_control("Border width", "edit-primary-border-w", border_width_options, "")
        + select_control("Border colour", "edit-primary-border-c", border_color_options, "")
        + select_control("Corner radius", "edit-primary-radius", radius_style_options, "")
        + select_control("Weight", "edit-primary-weight", auto_options([("medium", "Medium"), ("semibold", "Semibold"), ("bold", "Bold")]), "")
        + '</div>'
        '</div>'
    )
    secondary_style = (
        '<div class="group" data-group="style-secondary" hidden>'
        '<p class="inspector-sub">Secondary action appearance</p>'
        '<div class="edit-grid">'
        + select_control("Tone", "edit-secondary-tone", auto_options([("underline", "Underline"), ("outline", "Outline"), ("solid", "Solid")]), "")
        + select_control("Background", "edit-secondary-bg", action_bg_options, "")
        + select_control("Border width", "edit-secondary-border-w", border_width_options, "")
        + select_control("Border colour", "edit-secondary-border-c", border_color_options, "")
        + select_control("Corner radius", "edit-secondary-radius", radius_style_options, "")
        + select_control("Weight", "edit-secondary-weight", auto_options([("medium", "Medium"), ("semibold", "Semibold"), ("bold", "Bold")]), "")
        + '</div>'
        '</div>'
    )
    artifact_style = (
        '<div class="group" data-group="style-artifact" hidden>'
        '<p class="inspector-sub">Card / form appearance</p>'
        '<div class="edit-grid">'
        + select_control("Corner radius", "edit-artifact-radius", card_radius_options, "")
        + select_control("Border width", "edit-artifact-border-w", border_width_options, "")
        + select_control("Border colour", "edit-artifact-border-c", card_border_color_options, "")
        + select_control("Background", "edit-artifact-bg", card_bg_options, "")
        + select_control("Padding", "edit-artifact-padding", auto_options([("compact", "Compact (14px)"), ("comfortable", "Comfortable (20px)"), ("airy", "Airy (26px)")]), "")
        + '</div>'
        '</div>'
    )
    style_group = (
        '<div class="group" data-group="global">'
        '<p class="inspector-sub">Global variables, applied to the whole page</p>'
        '<div class="edit-grid">'
        + select_control("Colour mode", "edit-mode", mode_options, mode)
        + select_control("Font", "edit-font", font_options, font)
        + select_control("Density", "edit-density", density_options, density)
        + select_control("Palette mode", "edit-tonal", tonal_options, "true" if colour_initial.get("tonal") else "false")
        + select_control("Field ground", "edit-field", field_options, str(colour_initial.get("field") or "bg"))
        + select_control("Accent weight", "edit-accent", accent_options, str(colour_initial.get("accentWeight") or "visible"))
        + select_control("Display style", "edit-display", display_options, str(typo_initial.get("display") or "editorial"))
        + select_control("Alignment", "edit-align", align_options, str(typo_initial.get("align") or "left"))
        + text_control("Main colour", "edit-main", main, attrs='pattern="#[0-9a-fA-F]{6}"')
        + '</div>'
        '<div class="control"><div class="range-head"><label for="edit-radius">Corner radius</label>'
        '<output id="edit-radius-value" for="edit-radius">14px</output></div>'
        '<input id="edit-radius" name="edit-radius" type="range" min="0" max="28" step="1" value="14"></div>'
        '<div class="swatch"><i id="swatch" aria-hidden="true"></i><span>Palette source: palette.py, main ' + esc(main) + '</span></div>'
        '<p class="help">Global values propagate to every component in the frame. Element controls override them only for the selected layer.</p>'
        '</div>'
    )
    site_group = (
        '<div class="group" id="site-group" data-group="site" hidden>'
        '<p class="inspector-sub">Real site element</p>'
        '<p class="site-header-tag" id="site-element-name">Click an element in the live site preview, or pick one from Layers.</p>'
        '<div class="site-controls">'
        '<div class="control" id="site-content-wrap"><label for="site-content">Text</label>'
        '<textarea id="site-content" class="site-control" rows="2"></textarea></div>'
        '<div class="edit-grid">'
        '<div class="control"><div class="range-head"><label for="site-size">Font size</label>'
        '<output id="site-size-value" for="site-size">16px</output></div>'
        '<input id="site-size" class="site-control" type="range" min="10" max="96" step="1" value="16"></div>'
        + select_control("Weight", "site-weight", [("300", "300 Light"), ("400", "400 Regular"), ("500", "500 Medium"), ("600", "600 Semibold"), ("700", "700 Bold"), ("800", "800 Extra bold")], "400").replace('id="site-weight"', 'id="site-weight" class="site-control"')
        +         '<div class="control"><label for="site-color">Text colour</label>'
        '<input id="site-color" class="site-control" type="color"></div>'
        + select_control("Background", "site-bg-mode", [("", "Keep original"), ("color", "Custom colour"), ("transparent", "Transparent")], "").replace('id="site-bg-mode"', 'id="site-bg-mode" class="site-control"')
        + '<div class="control"><label for="site-bg-color">Background colour</label>'
        '<input id="site-bg-color" class="site-control" type="color"></div>'
        '<div class="control"><div class="range-head"><label for="site-border-width">Border width</label>'
        '<output id="site-border-width-value" for="site-border-width">0px</output></div>'
        '<input id="site-border-width" class="site-control" type="range" min="0" max="8" step="1" value="0"></div>'
        '<div class="control"><label for="site-border-color">Border colour</label>'
        '<input id="site-border-color" class="site-control" type="color"></div>'
        '<div class="control"><div class="range-head"><label for="site-radius">Corner radius</label>'
        '<output id="site-radius-value" for="site-radius">0px</output></div>'
        '<input id="site-radius" class="site-control" type="range" min="0" max="48" step="1" value="0"></div>'
        '<div class="control"><div class="range-head"><label for="site-padding">Padding</label>'
        '<output id="site-padding-value" for="site-padding">0px</output></div>'
        '<input id="site-padding" class="site-control" type="range" min="0" max="48" step="1" value="0"></div>'
        '</div>'
        '<div class="site-actions"><button type="button" class="btn btn-quiet" id="site-reset">Reset element</button></div>'
        '<p class="help">Edits apply live inside the preview. Export edited HTML downloads the modified page; source files stay untouched.</p>'
        '</div>'
        '</div>'
    )
    inspector_html = (
        '<aside class="inspector" id="inspector" aria-label="Component properties">'
        '<div class="inspector-head"><div><p class="inspector-eyebrow">Inspector</p>'
        '<h3 id="inspector-title">Canvas</h3></div>'
        '<button type="button" class="inspector-close" id="inspector-close" aria-label="Clear selection">×</button></div>'
        '<p class="inspector-empty" id="inspector-empty">Select a layer or click any component on the canvas to edit its content and style. Global variables below always apply to the whole page.</p>'
        + copy_group + headline_style + lead_style + primary_style + secondary_style + artifact_style + art_group + style_group + site_group +
        '</aside>'
    )
    quick_html = (
        '<div class="quick-select" role="group" aria-label="Layers">'
        '<button type="button" class="quick-btn" id="select-headline" data-select="copy.headline" aria-pressed="false">Headline</button>'
        '<button type="button" class="quick-btn" id="select-lead" data-select="copy.lead" aria-pressed="false">Lead</button>'
        '<button type="button" class="quick-btn" id="select-primary" data-select="copy.primary" aria-pressed="false">Primary action</button>'
        '<button type="button" class="quick-btn" id="select-secondary" data-select="copy.secondary" aria-pressed="false">Secondary action</button>'
        '<button type="button" class="quick-btn" id="select-artifact" data-select="artifact" aria-pressed="false">Card / form</button>'
        '<button type="button" class="quick-btn" id="select-art" data-select="art" aria-pressed="false">Background art</button>'
        '<button type="button" class="quick-btn" id="select-style" data-select="style" aria-pressed="false">Global style</button>'
        '</div>'
    )
    drawer_html = (
        '<aside class="mix-drawer" id="mix-drawer" hidden aria-label="Compare and mix directions">'
        '<div class="drawer-head"><h2>Compare &amp; mix</h2>'
        '<button type="button" class="btn btn-quiet" id="mix-close">Close</button></div>'
        '<p class="drawer-lead">Need a mix? Pick a base direction, compare the five on every axis and override properties. Conflicts show in the canvas status before export.</p>'
        '<section class="panel"><h2>What needs your call</h2>'
        '<p>Where the five disagree, answer each property question. Recommendations come from the brief, adjectives, references and local assets.</p>'
        f'<div class="compare">{"".join(compare_rows)}</div></section>'
        '<form id="answers-form" class="panel" aria-label="Property picker">'
        '<h2>Pick your properties</h2>'
        + base_control
        + '<div class="questions">' + "".join(q_html) + '</div>'
        '</form>'
        '</aside>'
    )

    body = (
        '<a class="skip" href="#main">Skip to content</a>'
        '<header class="top editor-top"><div class="wrap editor-top-inner"><h1 class="brand">'
        + brand_mark_html(brief, 2)
        + f'<span>{esc(brief.get("brand", "Design board"))}, canvas editor</span></h1>'
        f'<div class="tabs" role="tablist" aria-label="Directions">{"".join(tabs)}</div>'
        '<div class="top-actions">'
        '<button type="button" class="btn btn-quiet" id="mix-toggle" aria-expanded="false" aria-controls="mix-drawer">Compare &amp; mix</button>'
        '<button type="button" class="btn btn-quiet" id="refresh-btn">Refresh preview</button>'
        '<button type="button" class="btn btn-primary" id="export-btn">Export answers.json</button>'
        '</div></div></header>'
        '<main id="main"><div class="wrap editor-main">'
        '<div class="editor-workspace">'
        '<aside class="layers-panel" aria-label="Layers">'
        '<div class="side-head"><p class="side-eyebrow">Layers</p><span class="side-count">7</span></div>'
        + quick_html +
        '<p class="layers-hint">Select a layer or click directly on the canvas. Hover shows the outline; click opens its properties.</p>'
        '</aside>'
        '<section class="canvas-shell" aria-labelledby="preview-title">'
        '<div class="canvas-toolbar">'
        '<div class="canvas-title"><h2 id="preview-title">Direction 1 — ' + esc(first.get("name", "")) + '</h2>'
        '<p class="canvas-hint">Pick any of the five examples, click a component on the canvas, then edit its text, border, colour and layout on the right. Changes hot-reload in the preview.</p></div>'
        '<div class="canvas-links">'
        '<button type="button" class="open-frame" id="full-toggle" aria-pressed="false" title="Preview the full expanded page">Full page</button>'
        '<button type="button" class="open-frame" id="site-toggle" aria-pressed="false" hidden title="Preview and edit a local real site">Live site</button>'
        '<a id="open-frame" class="open-frame" href="frames/direction-1.html">Open full-size frame</a>'
        '</div>'
        '</div>'
        '<div class="canvas-stage" id="canvas-stage" data-selected="">'
        '<iframe class="preview-frame editor-frame" id="preview-frame" title="Selected direction preview" src="frames/direction-1.html"></iframe>'
        '<div class="hover-box" id="hover-box" hidden><span class="box-label" id="hover-label"></span></div>'
        '<div class="select-box" id="select-box" hidden><span class="box-label" id="select-label"></span>'
        '<i class="handle tl"></i><i class="handle tr"></i><i class="handle bl"></i><i class="handle br"></i></div>'
        '</div>'
        '<div class="canvas-foot"><p class="status" id="status" aria-live="polite"></p>'
        '<p class="help">Export answers.json to keep this mix. The five frames stay available at <code>frames/direction-1.html</code> … <code>frames/direction-5.html</code>.</p></div>'
        '</section>'
        + inspector_html +
        '</div>'
        + drawer_html +
        '</div></main>'
        f'<script type="application/json" id="design-data">{json_safe(design)}</script>'
        f'<script>{BOARD_JS}</script>'
    )
    return (
        "<!doctype html>\n<html lang=\"" + esc(brief.get("lang", "en")) + "\">\n<head>\n"
        '<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<title>{esc(brief.get("brand", "Design"))} design board</title>\n'
        f'<meta name="description" content="Five design directions compared, with property questions and a local editable board.">\n'
        f'<link rel="icon" href="{favicon_data_uri(main, 1)}">\n'
        "<style>\n" + css + "\n</style>\n</head>\n"
        '<body data-board="true" data-halo-waiver="design review board tool">\n' + body + "\n</body>\n</html>\n"
    )


# --------------------------------------------------------------------------- output / server / CLI

def _seed_resolved(design, direction_id, base_dir):
    resolved, conflicts = resolve_selection(design, {"base": direction_id, "axes": {}}, {}, base_dir=base_dir)
    if conflicts:
        raise ValueError("; ".join(c["message"] for c in conflicts))
    return resolved


def write_design_outputs(design, out_dir, include_final=False):
    out_dir = Path(out_dir)
    design = copy.deepcopy(design)
    design["questions"] = compare_directions(design)
    prepared = []
    for idx, direction in enumerate(design["directions"]):
        resolved = _seed_resolved(design, direction["id"], out_dir)
        frame_html = render_document(design, resolved, mode="frame", frame_id=direction["id"], asset_prefix="../")
        prepared.append((idx, frame_html))
    out_dir.mkdir(parents=True, exist_ok=True)
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    for idx, frame_html in prepared:
        (frames_dir / f"direction-{idx + 1}.html").write_text(frame_html, encoding="utf-8")
    (out_dir / "design.json").write_text(json.dumps(design, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "review.html").write_text(render_board(design), encoding="utf-8")
    return design


def stage_brief_assets(brief, brief_dir, out_dir):
    """Copy a supplied local art asset next to the design board and rewrite its relative path."""
    brief = copy.deepcopy(brief)
    art = brief.get("art")
    if not isinstance(art, dict):
        return brief
    asset = str(art.get("asset") or "").strip()
    if not asset:
        return brief
    out_dir = Path(out_dir)
    asset_path = Path(asset)
    if asset_path.is_absolute():
        src = asset_path
    else:
        if (out_dir / asset).is_file():
            return brief
        src = Path(brief_dir).resolve() / asset
    if not src.is_file():
        if art.get("mode") == "image":
            raise ValueError(f"art.asset not found: {asset}")
        return brief
    target_rel = f"assets/{src.name}"
    target = out_dir / target_rel
    target.parent.mkdir(parents=True, exist_ok=True)
    if src.resolve() != target.resolve():
        shutil.copyfile(src, target)
    art["asset"] = target_rel
    return brief


def _load_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"cannot read {path}: {exc}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON in {path}: {exc}")


def write_final_outputs(design, final, normalized, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "final.json").write_text(json.dumps(final, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "answers.normalized.json").write_text(json.dumps(normalized, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    resolved = final["resolved"]
    html = render_document(design, resolved, mode="full")
    (out_dir / "final.html").write_text(html, encoding="utf-8")


def _mtime_ms(path):
    try:
        return int(Path(path).stat().st_mtime * 1000)
    except OSError:
        return 0


def _resolve_site(site):
    """Return (root, entry, url_path) for a local site file or directory."""
    if not site:
        return None, None, ""
    p = Path(site).expanduser().resolve()
    if p.is_dir():
        root = p
        entry = p / "index.html"
    else:
        root = p.parent
        entry = p
    if not entry.is_file():
        raise ValueError(f"site site file not found: {site}")
    rel = entry.relative_to(root).as_posix()
    return root, entry, "/site/" + quote(rel)


def make_server(design_path, out_dir=None, port=8765, host="127.0.0.1", site=None):
    design_path = Path(design_path).resolve()
    out_dir = Path(out_dir).resolve() if out_dir else design_path.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer((host, int(port)), partial(_BoardHandler, directory=str(out_dir)))
    server.design_path = design_path
    server.out_dir = out_dir
    server.design_mtime = _mtime_ms(design_path)
    server.site_root, server.site_file, server.site_url = _resolve_site(site)
    server.site_mtime = _mtime_ms(server.site_file) if server.site_file else 0
    server.allow_reuse_address = True
    return server


class _BoardHandler(SimpleHTTPRequestHandler):
    server_version = "DesignBoard/1.0"

    def log_message(self, format, *args):
        return

    def translate_path(self, path):
        parsed = urlsplit(path).path
        site_root = getattr(self.server, "site_root", None)
        if parsed.startswith("/site/") and site_root:
            rel = unquote(parsed[len("/site/"):])
            root = Path(site_root).resolve()
            target = (root / rel).resolve()
            try:
                target.relative_to(root)
            except ValueError:
                return str(root / "__missing__")
            return str(target)
        return super().translate_path(path)

    def _json(self, code, payload):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _state(self):
        design_mtime = _mtime_ms(self.server.design_path)
        changed = False
        error = None
        if design_mtime != getattr(self.server, "design_mtime", 0):
            try:
                design = _load_json(self.server.design_path)
                errs = validate_design(design)
                if errs:
                    raise ValueError("; ".join(errs))
                write_design_outputs(design, self.server.out_dir)
                design_mtime = _mtime_ms(self.server.design_path)
                self.server.design_mtime = design_mtime
                self.server.design = design
                changed = True
            except Exception as exc:
                error = str(exc)
        site_changed = False
        site_file = getattr(self.server, "site_file", None)
        if site_file and Path(site_file).is_file():
            sm = _mtime_ms(site_file)
            if sm != getattr(self.server, "site_mtime", 0):
                self.server.site_mtime = sm
                site_changed = True
        if error:
            return self._json(409, {"ok": False, "error": error, "design_changed": True})
        return self._json(200, {
            "ok": True,
            "design_mtime": str(design_mtime),
            "design_changed": changed,
            "site_mtime": str(getattr(self.server, "site_mtime", 0) or ""),
            "site_changed": site_changed,
        })

    def do_GET(self):
        if self.path in ("/", ""):
            self.send_response(302)
            self.send_header("Location", "/review.html")
            self.end_headers()
            return
        if self.path.split("?", 1)[0] == "/api/state":
            return self._state()
        if self.path.split("?", 1)[0] == "/review.html" and getattr(self.server, "site_url", ""):
            raw = (self.server.out_dir / "review.html").read_bytes()
            attr = ('<body data-site-url="' + html.escape(self.server.site_url, quote=True) + '" ').encode("utf-8")
            raw = raw.replace(b"<body ", attr, 1)
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return
        return super().do_GET()

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length)
        try:
            body = json.loads(raw.decode("utf-8"))
        except Exception:
            return self._json(400, {"ok": False, "error": "invalid JSON"})
        if self.path == "/api/palette":
            main = body.get("main")
            tonal = bool(body.get("tonal", False))
            if not isinstance(main, str) or not MAIN_RE.match(main):
                return self._json(400, {"ok": False, "error": "main must be a 6-digit hex colour"})
            pal = build_palette(main, tonal=tonal)
            return self._json(200, {"ok": True, "css": palette_css(pal), "main": main.upper(), "tonal": tonal})
        if self.path == "/api/preview":
            design = body.get("design")
            answers = body.get("answers")
            checks = validate_design(design)
            if checks:
                return self._json(400, {"ok": False, "error": "invalid design", "errors": checks})
            try:
                resolved, conflicts = resolve_selection(
                    design,
                    (answers or {}).get("selection") if isinstance(answers, dict) else {},
                    (answers or {}).get("edits") if isinstance(answers, dict) else {},
                    base_dir=self.server.out_dir,
                )
            except Exception as exc:
                return self._json(400, {"ok": False, "error": str(exc), "conflicts": []})
            if conflicts:
                return self._json(400, {"ok": False, "conflicts": conflicts})
            preview_mode = body.get("mode") if body.get("mode") in ("frame", "full") else "frame"
            html = render_document(design, resolved, mode=preview_mode, frame_id="preview")
            (self.server.out_dir / "preview.html").write_text(html, encoding="utf-8")
            return self._json(200, {"ok": True, "url": "preview.html", "resolved": resolved, "mode": preview_mode})
        return self._json(404, {"ok": False, "error": "unknown endpoint"})


def schema_obj():
    return {
        "schema": SCHEMA_VERSION,
        "commands": {
            "init": "design_board.py init brief.json --out design/",
            "render": "design_board.py render design.json --out design/",
            "serve": "design_board.py serve design.json --out design/ [--port 8765] [--site path/to/site.html]",
            "apply": "design_board.py apply design.json --answers answers.json --out design/",
        },
        "brief": {
            "brand": "Alder", "main": "#0F6B62", "font": "Instrument Sans (optional; one of " + ", ".join(FONT_FAMILIES) + ")",
            "mode": "system | light | dark", "lang": "en | hu (optional)",
            "headline": "3-7 words (max 12)", "lead": "One sentence", "primary": "Verb + object",
            "secondary": "Optional secondary label", "adjectives": ["calm", "editorial"],
            "avoid": ["gradients", "dot patterns", "invented stats"], "references": ["short reference mechanism"],
            "differentiator": "One supplied fact", "fiveSecond": "What the visitor must see", "facts": [{"fact": "Supplied fact", "source": "Source"}],
            "app": {"label": "New notebook", "meta": "Context", "fields": ["Name"], "action": "Create", "altAction": "Import", "note": "Helper"},
            "task": {"type": "landing | app | component", "screens": [{"id": "home", "label": "Landing", "blocks": sorted(BLOCK_NAMES), "sections": "optional per-screen sections", "states": "optional per-screen states"}], "states": []},
            "sections": [{"type": sorted(SECTION_TYPES)}],
            "art": {"mode": "none | optional | scene | image | generate", "layout": "footer | cover | hero", "asset": "assets/scene.webp", "prompt": "Image prompt", "focal": "50% 40%", "alt": "Text", "scene": sorted(SCENES)},
        },
        "design": {
            "axes": AXES,
            "directions": "five entries, each with " + ", ".join(AXES) + "; pairwise differing on at least two axes",
            "questions": "up to five property questions generated from differing axes",
            "composition": list(COMPOSITIONS), "typography": {"font": list(FONT_FAMILIES), "display": list(DISPLAY_STYLES), "align": ["left", "center"]},
            "colour": {"field": list(FIELDS), "accentWeight": list(ACCENT_WEIGHTS), "mode": ["system", "light", "dark"], "tonal": "bool"},
            "art": {"mode": sorted(ART_MODES), "scene": sorted(SCENES), "asset": "local path", "prompt": "text", "focal": "50% 50%", "alt": "text", "fallback": "'scene'"},
            "artifact": list(ARTIFACTS), "density": list(DENSITIES), "motion": list(MOTIONS),
            "selection": {"base": "direction-1", "axes": {a: "direction-id" for a in AXES}},
            "answers": {"selection": {"base": "direction-1", "axes": {}}, "edits": {"copy": {}, "colour": {"main": "#2563EB", "mode": "system|light|dark", "tonal": "bool", "field": sorted(FIELDS), "accentWeight": sorted(ACCENT_WEIGHTS)}, "typography": {"font": "supported font", "display": sorted(DISPLAY_STYLES), "align": "left|center"}, "density": "", "radius": "tight|soft|round", "radius_px": "0-32", "styles": {"headline": {"size": "sm|md|lg|xl", "weight": "regular|medium|semibold|bold", "lineHeight": "tight|normal|loose", "tracking": "tight|normal|loose", "tone": "ink|muted|main"}, "lead": {"size": "sm|md|lg", "weight": "regular|medium|semibold", "lineHeight": "tight|normal|loose", "tone": "muted|ink|main"}, "primary": {"tone": "main|ink|outline", "background": "main|ink|surface|tint|transparent", "borderWidth": "none|thin|medium|thick", "borderColor": "main|ink|muted|inverse|surface", "radius": "inherit|square|soft|round|pill", "weight": "medium|semibold|bold"}, "secondary": {"tone": "underline|outline|solid", "background": "transparent|ink|surface|tint|main", "borderWidth": "none|thin|medium|thick", "borderColor": "main|ink|muted|inverse|surface", "radius": "inherit|square|soft|round|pill", "weight": "medium|semibold|bold"}, "artifact": {"radius": "inherit|square|soft|round", "borderWidth": "none|thin|medium|thick", "borderColor": "main|ink|muted|inverse", "background": "surface|bg|bg-subtle|transparent", "padding": "compact|comfortable|airy"}}, "art": {}}},
        },
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Design board: five directions, property questions, local editable board")
    sub = ap.add_subparsers(dest="cmd")
    init_p = sub.add_parser("init", help="Create design.json, five frames and review.html from a brief")
    init_p.add_argument("brief")
    init_p.add_argument("--out", default="design")
    render_p = sub.add_parser("render", help="Recompile frames and review.html from design.json")
    render_p.add_argument("design")
    render_p.add_argument("--out")
    serve_p = sub.add_parser("serve", help="Serve the local board with live preview and palette re-derivation")
    serve_p.add_argument("design")
    serve_p.add_argument("--out")
    serve_p.add_argument("--port", type=int, default=8765)
    serve_p.add_argument("--host", default="127.0.0.1")
    serve_p.add_argument("--site", default="", help="Optional local real site HTML file or directory to preview and edit in the canvas")
    apply_p = sub.add_parser("apply", help="Apply answers, expand the full task and write final artifact")
    apply_p.add_argument("design")
    apply_p.add_argument("--answers", required=True)
    apply_p.add_argument("--out")
    if argv is None:
        argv = sys.argv[1:]
    if not argv or argv[0] in ("--schema", "-h", "--help"):
        if argv and argv[0] == "--schema":
            print(json.dumps(schema_obj(), indent=2))
            return 0
        ap.print_help()
        return 0
    args = ap.parse_args(argv)
    try:
        if args.cmd == "init":
            out = Path(args.out)
            brief_path = Path(args.brief)
            brief = _load_json(brief_path)
            errs = validate_brief(brief)
            if errs:
                print("error: " + "; ".join(errs), file=sys.stderr)
                return 2
            brief = stage_brief_assets(brief, brief_path.resolve().parent, out)
            design = seed_design(brief)
            errs = validate_design(design)
            if errs:
                print("error: " + "; ".join(errs), file=sys.stderr)
                return 2
            design = write_design_outputs(design, out)
            print(f"wrote {out}/design.json, {out}/review.html and five frames")
            return 0
        if args.cmd == "render":
            design_path = Path(args.design)
            out = Path(args.out) if args.out else design_path.parent
            design = _load_json(design_path)
            errs = validate_design(design)
            if errs:
                print("error: " + "; ".join(errs), file=sys.stderr)
                return 2
            write_design_outputs(design, out)
            print(f"recompiled {out}/review.html and five frames")
            return 0
        if args.cmd == "serve":
            design_path = Path(args.design).resolve()
            out = Path(args.out).resolve() if args.out else design_path.parent
            design = _load_json(design_path)
            errs = validate_design(design)
            if errs:
                print("error: " + "; ".join(errs), file=sys.stderr)
                return 2
            if not (out / "frames" / "direction-1.html").is_file():
                write_design_outputs(design, out)
            server = make_server(design_path, out, port=args.port, host=args.host, site=args.site or None)
            host, port = server.server_address[:2]
            print(f"design board: http://{host}:{port}/review.html" + (f" (site {server.site_url})" if server.site_url else ""), flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
            finally:
                server.server_close()
            return 0
        if args.cmd == "apply":
            design_path = Path(args.design)
            out = Path(args.out) if args.out else design_path.parent
            design = _load_json(design_path)
            errs = validate_design(design)
            if errs:
                print("error: " + "; ".join(errs), file=sys.stderr)
                return 2
            answers = _load_json(args.answers)
            final, normalized, conflicts = apply_answers(design, answers, base_dir=out)
            if conflicts:
                print("error: " + "; ".join(f"{c['code']}: {c['message']}" for c in conflicts), file=sys.stderr)
                return 2
            write_final_outputs(design, final, normalized, out)
            print(f"wrote {out}/final.json, {out}/final.html and {out}/answers.normalized.json")
            return 0
    except ValueError as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 2
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
