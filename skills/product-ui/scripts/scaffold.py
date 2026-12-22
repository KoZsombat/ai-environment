#!/usr/bin/env python3
"""Compile a landing page from a compact JSON spec + palette.py tokens.

Usage:
  python3 scaffold.py --schema            # print the JSON schema and section types
  python3 scaffold.py spec.json --out page.html
  python3 scaffold.py spec.json -         # stdout

Why: writing 50 KB of HTML costs output tokens and wall time. A spec is ~2-6 KB;
the page is compiled deterministically with derived tokens, responsive layouts,
real states, animated disclosures, a working product panel and reduced-motion.
For unusual surfaces, multi-screen flows or AI chat, use SKILL.md/BUILD.md instead.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
try:
    from palette import build, css as palette_css
except Exception as exc:  # pragma: no cover
    print(f"error: cannot import palette.py next to scaffold.py ({exc})", file=sys.stderr)
    sys.exit(2)

GLYPHS = {
    "leaf": '<path d="M19 5C11 5 6 9 6 16c0 1.4.3 2.6.8 3.7C9 14 12.8 11.2 17 9.8c-3.4 2.3-6.4 5.4-8.2 9.7 1 .4 2 .5 3.2.5 6 0 9-5.4 9-15z" fill="currentColor"/>',
    "bolt": '<path d="M13 2L4 14h6l-1 8 9-12h-6l1-8z" fill="currentColor"/>',
    "wave": '<path d="M3 15c3-5 6-5 9 0s6 5 9 0M3 9c3-5 6-5 9 0s6 5 9 0" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    "node": '<circle cx="5" cy="12" r="2.5" fill="currentColor"/><circle cx="19" cy="6" r="2.5" fill="currentColor"/><circle cx="19" cy="18" r="2.5" fill="currentColor"/><path d="M7 11l9-4M7 13l9 4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    "check": '<path d="M4 12.5l4.6 4.5L20 6.5" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>',
    "sun": '<circle cx="12" cy="12" r="4" fill="currentColor"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M19.1 4.9L17 7M7 17l-2.1 2.1" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    "cross": '<path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z" fill="currentColor"/>',
}

STATUS_CLASS = {"ok": "s-ok", "wait": "s-wait", "info": "s-info", "warn": "s-warn", "bad": "s-bad"}
DEFAULT_REQUEST = {
    "kicker": "Request",
    "prompt": "Pick an open slot to start a request.",
    "idleState": "Waiting",
    "selectedPrompt": "Request {slot}. Add a name and a phone so the desk can confirm.",
    "pickFirst": "Pick an open slot first.",
    "missing": "Add a name and a phone number.",
    "nameLabel": "Name",
    "phoneLabel": "Phone",
    "reasonLabel": "Reason",
    "namePlaceholder": "Noor A.",
    "phonePlaceholder": "+1 555 0142",
    "reasonPlaceholder": "Recurring knee pain",
    "action": "Send request",
    "sentState": "Requested",
    "sentStatus": "Requested",
    "sentPrompt": "Request sent to the front desk.",
    "confirmAction": "Confirm visit",
    "confirmedState": "Confirmed",
    "confirmedStatus": "Confirmed",
    "confirmedPrompt": "Confirmed. Reminder queued for the patient.",
}
FONT_FAMILIES = {
    "Instrument Sans": "Instrument+Sans:wght@400;500;600;700",
    "Manrope": "Manrope:wght@400;500;600;700",
    "DM Sans": "DM+Sans:wght@400;500;600;700",
    "Bricolage Grotesque": "Bricolage+Grotesque:wght@400;500;600;700",
    "Plus Jakarta Sans": "Plus+Jakarta+Sans:wght@400;500;600;700",
    "Geist": "Geist:wght@400;500;600;700",
    "Inter Tight": "Inter+Tight:wght@400;500;600;700",
}
BANNED_HEADLINES = re.compile(r"(?i)\b(seamless|supercharge|unleash|elevate|empower|effortless|cutting-edge|next-gen|game-chang|world-class|all-in-one|reimagine|unlock)\b")
HERO_FAMILIES = {"split", "product-first", "centered", "editorial"}
SECTION_TYPES = {"rows", "steps", "split", "band", "faq", "cta"}
MAX_DIRECTION_CHARS = 160
MAX_FACT_CHARS = 200
MAX_SOURCE_CHARS = 120
MAX_WHERE_CHARS = 120
MAX_FACTS = 20
RETENTION_STANCES = {"none", "habit", "social", "combined"}


def esc(v) -> str:
    return html.escape(str(v), quote=True)


def words(s: str) -> int:
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'-]*", s or ""))


def glyph_svg(name: str, cls: str = "glyph") -> str:
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{GLYPHS[name]}</svg>'


def person_avatar() -> str:
    return ('<svg class="avatar" viewBox="0 0 32 32" aria-hidden="true" focusable="false">'
            '<rect width="32" height="32" rx="16" fill="var(--surface-active)"/>'
            '<circle cx="16" cy="12" r="5.2" fill="var(--accent)"/>'
            '<path d="M6 29c1.2-6 5-9 10-9s8.8 3 10 9" fill="var(--main)"/>'
            '</svg>')


def _validate_direction_text(value, label: str, errs: list[str]) -> None:
    if value is None:
        return
    if not isinstance(value, str) or not value.strip():
        errs.append(f"{label} must be a non-empty string")
    elif len(value.strip()) > MAX_DIRECTION_CHARS:
        errs.append(f"{label} is {len(value.strip())} chars; keep it to {MAX_DIRECTION_CHARS}")


def _validate_facts(raw, label: str, errs: list[str]) -> None:
    if raw is None:
        return
    if not isinstance(raw, list):
        errs.append(f"{label} must be a list of {{fact, source, where?}} objects")
        return
    if len(raw) > MAX_FACTS:
        errs.append(f"{label} allows at most {MAX_FACTS} entries (got {len(raw)})")
        return
    for i, item in enumerate(raw):
        if not isinstance(item, dict):
            errs.append(f"{label}[{i}] must be an object with fact, source and optional where")
            continue
        for key, limit in (("fact", MAX_FACT_CHARS), ("source", MAX_SOURCE_CHARS)):
            v = item.get(key)
            if not isinstance(v, str) or not v.strip():
                errs.append(f"{label}[{i}].{key} must be a non-empty string")
            elif len(v.strip()) > limit:
                errs.append(f"{label}[{i}].{key} is {len(v.strip())} chars; keep it to {limit}")
        where = item.get("where")
        if where is not None:
            if not isinstance(where, str):
                errs.append(f"{label}[{i}].where must be a string")
            elif len(where.strip()) > MAX_WHERE_CHARS:
                errs.append(f"{label}[{i}].where is {len(where.strip())} chars; keep it to {MAX_WHERE_CHARS}")


def _validate_style(st: dict, errs: list[str]) -> None:
    _validate_direction_text(st.get("differentiator"), "style.differentiator", errs)
    five, alias = st.get("fiveSecond"), st.get("five_second")
    if five is not None and alias is not None and five != alias:
        errs.append("style.fiveSecond and style.five_second are aliases; pass one (or the same value)")
    if five is not None:
        _validate_direction_text(five, "style.fiveSecond", errs)
    elif alias is not None:
        _validate_direction_text(alias, "style.five_second", errs)
    _validate_facts(st.get("facts"), "style.facts", errs)
    retention = st.get("retention")
    if retention is not None:
        if not isinstance(retention, str) or retention.strip().lower() not in RETENTION_STANCES:
            errs.append("style.retention must be one of: none, habit, social, combined")


def validate(spec: dict) -> list[str]:
    errs: list[str] = []
    for key in ("brand", "glyph", "main", "hero", "sections"):
        if key not in spec:
            errs.append(f"missing required key: {key}")
    if errs:
        return errs
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(spec["main"])):
        errs.append("main must be a 6-digit hex, e.g. #2F6BFF")
    if spec["glyph"] not in GLYPHS:
        errs.append(f"glyph must be one of: {', '.join(GLYPHS)}")
    font = spec.get("font", "Instrument Sans")
    if font not in FONT_FAMILIES:
        errs.append(f"font must be one of: {', '.join(FONT_FAMILIES)}")
    comp = spec.get("composition", {})
    if comp.get("hero", "split") not in HERO_FAMILIES:
        errs.append(f"composition.hero must be one of: {', '.join(sorted(HERO_FAMILIES))}")
    h = spec["hero"]
    if not isinstance(h, dict):
        errs.append("hero must be an object")
    else:
        for k in ("headline", "lead", "cta"):
            if not h.get(k):
                errs.append(f"hero.{k} is required")
        if h.get("headline"):
            n = words(h["headline"])
            if n < 3 or n > 7:
                errs.append(f"hero.headline must be 3-7 words (got {n}); update the copy")
            if BANNED_HEADLINES.search(h["headline"]):
                errs.append("hero.headline uses a banned buzzword; say the mechanism plainly")
        panel = h.get("panel")
        if not isinstance(panel, dict):
            errs.append("hero.panel object is required (title + tabs with rows, or title + schedule)")
        else:
            schedule = panel.get("schedule")
            if isinstance(schedule, dict) and isinstance(schedule.get("rows"), list) and schedule.get("rows"):
                for i, r in enumerate(schedule.get("rows", [])):
                    if not isinstance(r, dict) or not r.get("name") or not r.get("status"):
                        errs.append(f"hero.panel.schedule.rows[{i}] needs name and status")
                if panel.get("request") is not None and panel.get("request") is not False and not isinstance(panel.get("request"), dict):
                    errs.append("hero.panel.request must be an object or false")
                chart = panel.get("chart") or {}
                if chart and not (chart.get("days") or chart.get("bars")):
                    errs.append("hero.panel.chart needs days[] or bars[]")
            else:
                tabs = panel.get("tabs")
                if not isinstance(tabs, list) or not tabs:
                    errs.append("hero.panel needs schedule.rows[] or tabs with rows[]")
                else:
                    for i, t in enumerate(tabs):
                        if not isinstance(t, dict) or not t.get("label") or not isinstance(t.get("rows"), list):
                            errs.append(f"hero.panel.tabs[{i}] needs label and rows[]")
    secs = spec["sections"]
    if not isinstance(secs, list) or not secs:
        errs.append("sections must be a non-empty list")
    else:
        is_cta = False
        for i, s in enumerate(secs):
            if not isinstance(s, dict):
                errs.append(f"sections[{i}] must be an object")
                continue
            t = s.get("type")
            if t not in SECTION_TYPES:
                errs.append(f"sections[{i}].type must be one of: {', '.join(sorted(SECTION_TYPES))}")
                continue
            if not s.get("title"):
                errs.append(f"sections[{i}].title is required")
            if t in ("rows", "steps", "faq") and not s.get("items"):
                errs.append(f"sections[{i}].items is required for type {t}")
            if t == "faq":
                for j, it in enumerate(s.get("items", [])):
                    if not it.get("q") or not it.get("a"):
                        errs.append(f"sections[{i}].items[{j}] needs q and a")
            if t == "cta":
                is_cta = True
                if not s.get("action"):
                    errs.append(f"sections[{i}].action label is required for cta")
        if not is_cta:
            errs.append("sections must include one cta section (the #start anchor)")
    st = spec.get("style")
    if st is not None:
        if not isinstance(st, dict):
            errs.append("style must be an object")
        else:
            _validate_style(st, errs)
    _validate_facts(spec.get("facts"), "facts", errs)
    return errs


def render_console(panel: dict, brand: str) -> str:
    """Full-fidelity operations console: schedule rows, selectable days, request -> confirm flow."""
    schedule = panel["schedule"]
    chart = panel.get("chart") or {}
    raw_request = panel.get("request", True)
    if raw_request is False:
        request = {}
    elif isinstance(raw_request, dict):
        request = {**DEFAULT_REQUEST, **raw_request}
    else:
        request = dict(DEFAULT_REQUEST)
    rows_html = []
    for i, r in enumerate(schedule.get("rows", [])):
        tone = STATUS_CLASS.get(r.get("tone", "info"), "s-info")
        is_open = bool(r.get("open"))
        label = f'{r.get("time", "")}, {r.get("name", "")}'
        body = (
            f'<span class="crow-time">{esc(r.get("time", ""))}</span>'
            f'<span class="crow-body"><strong>{esc(r.get("name", ""))}</strong><span>{esc(r.get("meta", ""))}</span></span>'
            f'<span class="status {tone}" data-row-status>{esc(r.get("status", ""))}</span>'
        )
        if is_open:
            rows_html.append(
                f'<button class="crow crow-open" type="button" aria-pressed="false" data-slot="{i}" data-label="{esc(label)}">{body}</button>'
            )
        else:
            rows_html.append(f'<div class="crow">{body}</div>')
    days = chart.get("days") or []
    day_html = []
    day_detail = ""
    selected_day = int(chart.get("selected", 0) or 0)
    if days:
        vals = [float(d.get("value", 0)) for d in days]
        maxv = max(vals or [1]) or 1
        if selected_day < 0 or selected_day >= len(days):
            selected_day = 0
        for j, d in enumerate(days):
            pct = max(6, round((float(d.get("value", 0)) / maxv) * 100))
            sel = j == selected_day
            detail = d.get("detail", f'{d.get("label", "")}: {d.get("value", "")}')
            if sel:
                day_detail = detail
            day_html.append(
                f'<button class="daybtn" type="button" data-detail="{esc(detail)}" aria-pressed="{"true" if sel else "false"}" aria-label="{esc(d.get("label", ""))}, {esc(str(d.get("value", "")))}">'
                f'<span class="daytrack"><span class="daybar" style="--h:{pct}%"></span></span>'
                f'<span class="daylabel">{esc(d.get("label", ""))}</span></button>'
            )
    chart_html = ""
    if days or chart.get("bars"):
        if days:
            bars_part = f'<div class="days" role="group" aria-label="{esc(chart.get("label", "Open slots"))}">{"".join(day_html)}</div>'
        else:
            vals = [float(x) for x in chart.get("bars", []) if isinstance(x, (int, float))]
            maxv = max(vals or [1]) or 1
            bars = "".join(
                f'<span class="bar" style="--h:{max(8, round((float(x) / maxv) * 100))}%"></span>'
                for x in vals
            )
            bars_part = f'<div class="bars" aria-hidden="true">{bars}</div>'
        chart_html = (
            '<div class="chartbox">'
            f'<div class="c-head"><span class="c-title">{esc(chart.get("label", "Activity"))}</span>'
            f'<span class="c-note">{esc(chart.get("note", ""))}</span></div>'
            f'{bars_part}'
            f'<p class="day-detail" aria-live="polite">{esc(day_detail)}</p>'
            '</div>'
        )
    req_html = ""
    if request:
        req_html = (
            '<div class="request" data-request '
            f'data-pick-first="{esc(request.get("pickFirst", "Pick an open slot first."))}" '
            f'data-missing="{esc(request.get("missing", "Add a name and a phone number."))}" '
            f'data-selected-prompt="{esc(request.get("selectedPrompt", "Request {slot}. Add a name and a phone so the desk can confirm."))}" '
            f'data-sent-state="{esc(request.get("sentState", "Requested"))}" '
            f'data-sent-status="{esc(request.get("sentStatus", "Requested"))}" '
            f'data-sent-prompt="{esc(request.get("sentPrompt", "Request sent to the front desk."))}" '
            f'data-confirmed-state="{esc(request.get("confirmedState", "Confirmed"))}" '
            f'data-confirmed-status="{esc(request.get("confirmedStatus", "Confirmed"))}" '
            f'data-confirmed-prompt="{esc(request.get("confirmedPrompt", "Confirmed. Reminder queued for the patient."))}">'
            f'<div class="req-head"><p class="req-kicker">{esc(request.get("kicker", "Request"))}</p>'
            f'<span class="status s-info" data-req-state>{esc(request.get("idleState", "Waiting"))}</span></div>'
            f'<p class="req-prompt" data-req-prompt>{esc(request.get("prompt", "Pick an open slot to start a request."))}</p>'
            '<form class="req-form" id="req-form" novalidate>'
            '<div class="req-fields">'
            f'<label>{esc(request.get("nameLabel", "Name"))}<input id="req-name" name="name" type="text" autocomplete="name" placeholder="{esc(request.get("namePlaceholder", "Noor A."))}"></label>'
            f'<label>{esc(request.get("phoneLabel", "Phone"))}<input id="req-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" placeholder="{esc(request.get("phonePlaceholder", "+1 555 0142"))}"></label>'
            f'<label>{esc(request.get("reasonLabel", "Reason"))}<input id="req-reason" name="reason" type="text" placeholder="{esc(request.get("reasonPlaceholder", "Recurring knee pain"))}"></label>'
            '</div>'
            f'<div class="req-actions"><button class="btn btn-primary" type="submit">{esc(request.get("action", "Send request"))}</button></div>'
            '<p class="req-status" role="status" aria-live="polite"></p>'
            '</form>'
            '<div class="req-desk" hidden>'
            f'<p data-desk-msg></p><button class="btn btn-primary" type="button" data-confirm-btn>{esc(request.get("confirmAction", "Confirm visit"))}</button>'
            '</div>'
            '</div>'
        )
    badge_tone = STATUS_CLASS.get(panel.get("tone", "ok"), "s-ok")
    return (
        '<aside class="panel console" aria-label="Product preview" data-confirm-note="' + esc(schedule.get("confirmNote", "")) + '">'
        '<div class="panel-head">'
        f'<div><p class="panel-kicker">{esc(panel.get("meta", brand))}</p>'
        f'<h2 class="panel-title">{esc(panel.get("title", "Overview"))}</h2></div>'
        f'<span class="status {badge_tone}">{esc(panel.get("badge", "Live"))}</span>'
        '</div>'
        '<div class="console-grid">'
        '<div class="sched"><div class="c-head">'
        f'<span class="c-title">{esc(schedule.get("title", "Today"))}</span>'
        f'<span class="c-note" data-count>{esc(schedule.get("note", ""))}</span></div>'
        f'<div class="sched-list">{"".join(rows_html)}</div></div>'
        f'{chart_html}'
        '</div>'
        f'{req_html}'
        '<div class="console-foot">'
        f'<span>{esc(panel.get("footer", "Illustrative preview data"))}</span>'
        f'<span class="panel-action">{esc(panel.get("action", ""))}</span>'
        '</div>'
        '</aside>'
    )


def render_panel(panel: dict, brand: str) -> str:
    if isinstance(panel.get("schedule"), dict):
        return render_console(panel, brand)
    tabs = panel.get("tabs", [])
    tid = "ptab"
    tabs_html = []
    panels_html = []
    for i, t in enumerate(tabs):
        selected = i == 0
        label = esc(t.get("label", "View"))
        tabs_html.append(
            f'<button class="ptab" type="button" role="tab" id="{tid}-{i}" aria-controls="{tid}-p-{i}" '
            f'aria-selected="{"true" if selected else "false"}" tabindex="{0 if selected else -1}">{label}</button>'
        )
        rows = []
        for r in t.get("rows", []):
            tone = STATUS_CLASS.get(r.get("tone", "info"), "s-info")
            rows.append(
                '<li class="prow">'
                f'{person_avatar()}'
                f'<span class="prow-text"><strong>{esc(r.get("name", ""))}</strong><span>{esc(r.get("meta", ""))}</span></span>'
                f'<span class="status {tone}">{esc(r.get("status", ""))}</span>'
                '</li>'
            )
        foot = f'<p class="ptab-foot">{esc(t.get("footer", ""))}</p>' if t.get("footer") else ""
        panels_html.append(
            f'<div class="ptab-panel" id="{tid}-p-{i}" role="tabpanel" aria-labelledby="{tid}-{i}"'
            f'{" hidden" if not selected else ""}><ul class="plist">{"".join(rows)}</ul>{foot}</div>'
        )
    chart = panel.get("chart") or {}
    bars = chart.get("bars") or []
    bars_html = ""
    if bars:
        maxv = max([float(x) for x in bars if isinstance(x, (int, float))] or [1]) or 1
        items = "".join(
            f'<span class="bar" style="--h:{max(8, round((float(x) / maxv) * 100))}%"></span>'
            for x in bars if isinstance(x, (int, float))
        )
        bars_html = (
            '<div class="chart">'
            f'<div class="chart-head"><span class="chart-label">{esc(chart.get("label", "Activity"))}</span>'
            f'<span class="chart-note">{esc(chart.get("note", ""))}</span></div>'
            f'<div class="bars" aria-hidden="true">{items}</div>'
            '</div>'
        )
    tabs_block = f'<div class="tabs" role="tablist" aria-label="Panel views">{"".join(tabs_html)}</div>' if len(tabs) > 1 else ""
    return (
        '<aside class="panel" aria-label="Product preview">'
        '<div class="panel-head">'
        f'<div><p class="panel-kicker">{esc(panel.get("meta", brand))}</p>'
        f'<h2 class="panel-title">{esc(panel.get("title", "Overview"))}</h2></div>'
        f'<span class="status {STATUS_CLASS.get(panel.get("tone", "ok"), "s-ok")}">{esc(panel.get("badge", "Live"))}</span>'
        '</div>'
        f'{tabs_block}<div class="panel-body">{"".join(panels_html)}</div>{bars_html}'
        f'<div class="panel-foot"><span>{esc(panel.get("footer", "Illustrative preview data"))}</span>'
        f'<span class="panel-action">{esc(panel.get("action", "View all"))}</span></div>'
        '</aside>'
    )


def render_hero(spec: dict, sec_id: str) -> str:
    h = spec["hero"]
    brand = esc(spec["brand"])
    primary_href = "#start"
    secondary = h.get("secondary")
    sec_link = "#" + sec_id if secondary else ""
    sec_el = f'<a class="btn btn-ghost" href="{sec_link}">{esc(secondary)}</a>' if secondary else ""
    objection = f'<p class="hero-note">{esc(h.get("objection"))}</p>' if h.get("objection") else ""
    cta_note = f'<p class="cta-note">{esc(h.get("cta_note"))}</p>' if h.get("cta_note") else ""
    panel = render_panel(h["panel"], brand)
    family = spec.get("composition", {}).get("hero", "split")
    return (
        f'<header class="hero hero--{family}" id="top">'
        '<div class="wrap hero-grid">'
        '<div class="hero-copy">'
        f'<p class="hero-kicker">{esc(h.get("kicker", spec["brand"]))}</p>'
        f'<h1>{esc(h["headline"])}</h1>'
        f'<p class="lead">{esc(h["lead"])}</p>'
        f'<div class="hero-actions"><a class="btn btn-primary" href="{primary_href}">{esc(h["cta"])}</a>{sec_el}</div>'
        f'{cta_note}{objection}'
        '</div>'
        f'<div class="hero-visual">{panel}</div>'
        '</div></header>'
    )


def render_rows(s: dict, sid: str) -> str:
    items = []
    for i, it in enumerate(s.get("items", []), 1):
        items.append(
            '<li class="rule-row">'
            f'<span class="rule-num">{i:02d}</span>'
            f'<div><h3>{esc(it.get("title", ""))}</h3><p>{esc(it.get("body", ""))}</p></div>'
            '</li>'
        )
    intro = f'<p class="sec-body">{esc(s.get("body"))}</p>' if s.get("body") else ""
    return (
        f'<section class="section rows-sec" id="{sid}">'
        '<div class="wrap rows-grid">'
        f'<div class="sec-head"><h2>{esc(s["title"])}</h2>{intro}</div>'
        f'<ol class="ruled">{"".join(items)}</ol>'
        '</div></section>'
    )


def render_steps(s: dict, sid: str) -> str:
    items = []
    for i, it in enumerate(s.get("items", []), 1):
        items.append(
            '<li class="step">'
            f'<span class="step-num">{i:02d}</span>'
            f'<h3>{esc(it.get("title", ""))}</h3><p>{esc(it.get("body", ""))}</p>'
            '</li>'
        )
    body = f'<p class="sec-body">{esc(s.get("body"))}</p>' if s.get("body") else ""
    return (
        f'<section class="section steps-sec" id="{sid}">'
        f'<div class="wrap"><div class="sec-head"><h2>{esc(s["title"])}</h2>{body}</div>'
        f'<ol class="steps">{"".join(items)}</ol></div></section>'
    )


def render_split(s: dict, sid: str) -> str:
    bullets = "".join(f'<li>{esc(b)}</li>' for b in s.get("bullets", []))
    bullets_html = f'<ul class="checks">{bullets}</ul>' if bullets else ""
    p = s.get("panel") or {}
    lines = "".join(f'<li>{esc(x)}</li>' for x in p.get("lines", []))
    panel_html = ""
    if p:
        panel_html = (
            '<div class="mini-panel">'
            f'<div class="mp-head"><span class="panel-kicker">{esc(p.get("kicker", s["title"]))}</span>'
            f'<span class="status s-ok">{esc(p.get("badge", "Ready"))}</span></div>'
            f'<h3>{esc(p.get("title", ""))}</h3>'
            f'<ul class="mp-lines">{lines}</ul>'
            f'<p class="mp-foot">{esc(p.get("footer", ""))}</p>'
            '</div>'
        )
    return (
        f'<section class="section split-sec" id="{sid}">'
        '<div class="wrap split-grid">'
        f'<div><h2>{esc(s["title"])}</h2><p class="sec-body">{esc(s.get("body", ""))}</p>{bullets_html}</div>'
        f'<div>{panel_html}</div>'
        '</div></section>'
    )


def render_band(s: dict, sid: str) -> str:
    points = "".join(f'<li>{esc(x)}</li>' for x in s.get("points", []))
    pts_html = f'<ul class="band-list">{points}</ul>' if points else ""
    return (
        f'<section class="band" id="{sid}">'
        '<div class="wrap band-grid">'
        f'<div><h2>{esc(s["title"])}</h2><p>{esc(s.get("body", ""))}</p></div>'
        f'<div>{pts_html}</div>'
        '</div></section>'
    )


def render_faq(s: dict, sid: str) -> str:
    items = []
    for i, it in enumerate(s.get("items", [])):
        pid = f"{sid}-a{i}"
        items.append(
            '<div class="faq-item">'
            f'<button class="faq-btn" type="button" aria-expanded="false" aria-controls="{pid}">'
            f'<span>{esc(it["q"])}</span><span class="faq-x" aria-hidden="true"><svg viewBox="0 0 16 16" class="ic"><path d="M3 8h10M8 3v10" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></span>'
            '</button>'
            f'<div class="faq-a" id="{pid}" aria-hidden="true"><div class="faq-a-in"><p>{esc(it["a"])}</p></div></div>'
            '</div>'
        )
    body = f'<p class="sec-body">{esc(s.get("body"))}</p>' if s.get("body") else ""
    return (
        f'<section class="section faq-sec" id="{sid}">'
        f'<div class="wrap faq-wrap"><div class="sec-head"><h2>{esc(s["title"])}</h2>{body}</div>'
        f'<div class="faq-list">{"".join(items)}</div></div></section>'
    )


def render_cta(s: dict, sid: str) -> str:
    action = esc(s["action"])
    helper = f'<p class="form-helper">{esc(s.get("helper"))}</p>' if s.get("helper") else ""
    consent = f'<p class="form-consent">{esc(s.get("consent"))}</p>' if s.get("consent") else ""
    return (
        f'<section class="section cta-sec" id="start">'
        '<div class="wrap cta-grid">'
        f'<div><h2>{esc(s["title"])}</h2><p class="sec-body">{esc(s.get("body", ""))}</p>{helper}</div>'
        '<form class="cta-form" id="cta-form" novalidate>'
        '<div class="field"><label for="cta-email">Email</label>'
        '<input id="cta-email" name="email" type="email" autocomplete="email" inputmode="email" placeholder="name@clinic.example" aria-describedby="cta-status">'
        '</div>'
        f'<button class="btn btn-primary" type="submit">{action}</button>'
        '<p class="form-status" id="cta-status" role="status" aria-live="polite"></p>'
        f'{consent}'
        '</form>'
        '</div></section>'
    )


def render_section(s: dict, idx: int) -> tuple[str, str]:
    t = s["type"]
    sid = "start" if t == "cta" else f"sec-{idx}"
    renderers = {"rows": render_rows, "steps": render_steps, "split": render_split, "band": render_band, "faq": render_faq, "cta": render_cta}
    return sid, renderers[t](s, sid)


CSS = r"""
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:auto}
body{margin:0;background:var(--bg);color:var(--text);font-family:var(--font);font-size:var(--fs-16);line-height:1.55;-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}
img,svg{display:block;max-width:100%}
button,input{font:inherit}
a{color:inherit}
.skip{position:absolute;left:-999px;top:8px;background:var(--surface);color:var(--text);padding:10px 14px;border-radius:var(--r-sm);z-index:20}
.skip:focus{left:8px}
:focus-visible{outline:2px solid var(--main);outline-offset:2px}
::selection{background:var(--main);color:var(--on-main)}
.wrap{width:min(var(--wrap),100% - 48px);margin:0 auto}
.glyph{width:24px;height:24px;color:var(--main);flex:none}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:46px;padding:0 20px;border-radius:var(--r-pill);border:0;font-size:14px;font-weight:600;line-height:1;text-decoration:none;cursor:pointer;transition:background-color .12s var(--ease),color .12s var(--ease),transform .08s var(--ease)}
.btn-primary{background:var(--main);color:var(--on-main)}
.btn-primary:hover{background:var(--main-hover)}
.btn-primary:active{transform:scale(.98)}
.btn-ghost{background:transparent;color:var(--text);box-shadow:inset 0 0 0 1px var(--border)}
.btn-ghost:hover{background:var(--surface-hover)}
.btn-ghost:active{transform:scale(.98)}
.site-head{position:sticky;top:0;z-index:10;background:var(--bg);border-bottom:1px solid var(--border-subtle)}
.nav{display:flex;align-items:center;gap:24px;min-height:68px}
.brand{display:inline-flex;align-items:center;gap:9px;min-height:44px;font-size:var(--fs-18);font-weight:600;letter-spacing:-.02em;text-decoration:none}
.nav-links{display:flex;align-items:center;gap:22px;margin-left:auto}
.nav-links a{font-size:14px;color:var(--text-muted);text-decoration:none;padding:8px 0}
.nav-links a:hover{color:var(--text)}
.nav-cta{margin-left:4px}
.nav-toggle{display:none;margin-left:auto;width:48px;height:48px;min-width:48px;border-radius:var(--r-sm);border:0;background:transparent;color:var(--text);cursor:pointer;align-items:center;justify-content:center}
.nav-toggle svg{width:20px;height:20px}
.nav-menu{display:grid;grid-template-rows:0fr;margin:0 24px;opacity:0;transition:grid-template-rows .22s var(--ease),opacity .18s var(--ease)}
.nav-menu-in{overflow:hidden}
.nav-menu.open{grid-template-rows:1fr;opacity:1}
.nav-menu ul{list-style:none;margin:0;padding:6px 0 14px;display:grid;gap:4px}
.nav-menu a,.nav-menu .nav-menu-cta{display:flex;align-items:center;min-height:44px;padding:0 12px;border-radius:var(--r-sm);text-decoration:none;font-size:var(--fs-15);color:var(--text)}
.nav-menu a:hover{background:var(--surface-hover)}
.hero{padding:56px 0 72px;position:relative;overflow:hidden}
.hero-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.08fr);gap:48px;align-items:center}
.hero--product-first .hero-grid,.hero--centered .hero-grid,.hero--editorial .hero-grid{grid-template-columns:minmax(0,1fr)}
.hero--centered .hero-copy{max-width:760px;margin:0 auto;text-align:center}
.hero--centered .hero-actions{justify-content:center}
.hero--product-first .hero-visual{max-width:960px;margin:8px auto 0;width:100%}
.hero--editorial .hero-grid{grid-template-columns:minmax(0,1.25fr) minmax(0,.75fr);gap:24px 48px;align-items:end}
.hero--editorial .hero-copy{display:contents}
.hero--editorial .hero-kicker{grid-column:1/-1;margin:0}
.hero--editorial h1{grid-column:1;margin:0}
.hero--editorial .lead{grid-column:2}
.hero--editorial .hero-actions{grid-column:2}
.hero--editorial .hero-note{grid-column:2}
.hero--editorial .hero-visual{grid-column:1/-1;margin-top:18px}
.hero-kicker{font:500 13px/1.4 var(--font-mono);color:var(--main);margin:0 0 14px}
h1{font-size:var(--fs-58);line-height:1.03;letter-spacing:-.035em;font-weight:600;margin:0 0 18px;text-wrap:balance}
.lead{font-size:var(--fs-18);line-height:1.55;color:var(--text-muted);max-width:46ch;margin:0 0 24px;text-wrap:pretty}
.hero-actions{display:flex;flex-wrap:wrap;gap:10px}
.cta-note{font-size:13px;line-height:1.4;color:var(--text-muted);margin:12px 0 0}
.hero-note{font-size:13px;line-height:1.45;color:var(--text-muted);margin:14px 0 0;max-width:44ch}
.hero-visual{position:relative;min-width:0}
.hero-visual::before{content:"";position:absolute;inset:18px -18px -18px 18px;border-radius:var(--r-lg);background:var(--accent-subtle);z-index:-1}
.panel{background:var(--surface);border-radius:var(--r-lg);box-shadow:0 0 0 1px var(--border),var(--shadow);padding:16px;min-width:0}
.panel-head,.mini-panel .mp-head{display:flex;align-items:flex-start;justify-content:space-between;gap:12px}
.panel-kicker{font:500 12px/1.4 var(--font-mono);color:var(--text-muted);margin:0 0 4px}
.panel-title{font-size:18px;line-height:1.3;font-weight:600;margin:0;letter-spacing:-.01em}
.status{display:inline-flex;align-items:center;height:24px;padding:0 9px;border-radius:var(--r-pill);font-size:12px;font-weight:600;line-height:1;white-space:nowrap}
.s-ok{background:var(--accent-subtle);color:var(--accent)}
.s-wait{background:var(--main-subtle);color:var(--main)}
.s-info{background:var(--surface-hover);color:var(--text-muted)}
.s-warn{background:color-mix(in srgb,var(--warning) 14%,var(--surface));color:var(--warning)}
.s-bad{background:color-mix(in srgb,var(--danger) 14%,var(--surface));color:var(--danger)}
.tabs{display:flex;gap:4px;margin:14px 0 8px;padding:3px;border-radius:var(--r-sm);background:var(--bg-subtle)}
.ptab{flex:1;min-height:44px;border:0;border-radius:var(--r-sm);background:transparent;color:var(--text-muted);font-size:var(--fs-13);font-weight:500;cursor:pointer;padding:0 10px}
.ptab[aria-selected="true"]{background:var(--surface);color:var(--text);box-shadow:0 0 0 1px var(--border-subtle)}
.panel-body{min-height:224px}
.ptab-panel[hidden]{display:none}
.plist{list-style:none;margin:0;padding:0}
.prow{display:flex;align-items:center;gap:10px;padding:10px 4px;border-bottom:1px solid var(--border-subtle)}
.prow:last-child{border-bottom:0}
.avatar{width:32px;height:32px;border-radius:var(--r-pill);flex:none}
.prow-text{display:grid;gap:1px;min-width:0;flex:1}
.prow-text strong{font-size:14px;line-height:1.35;font-weight:600}
.prow-text span{font-size:13px;line-height:1.4;color:var(--text-muted)}
.ptab-foot{font-size:12px;line-height:1.45;color:var(--text-muted);margin:8px 4px 0}
.chart{margin-top:12px;padding-top:12px;border-top:1px solid var(--border-subtle)}
.chart-head{display:flex;justify-content:space-between;align-items:baseline;gap:12px}
.chart-label{font-size:13px;font-weight:500;color:var(--text)}
.chart-note{font-size:12px;color:var(--text-muted)}
.bars{display:flex;align-items:flex-end;gap:6px;height:46px;margin-top:8px}
.bar{flex:1;height:var(--h);min-height:4px;border-radius:3px;background:var(--accent)}
.bar:nth-child(2n){background:var(--main)}
.panel-foot{display:flex;justify-content:space-between;gap:12px;margin-top:14px;padding-top:10px;border-top:1px solid var(--border-subtle);font-size:12px;line-height:1.4;color:var(--text-muted)}
.panel-action{color:var(--main);font-weight:600}
.console{padding:16px}
.console-grid{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,.9fr);gap:14px;margin-top:12px}
.c-head{display:flex;justify-content:space-between;align-items:baseline;gap:10px;margin-bottom:4px}
.c-title{font-size:var(--fs-13);font-weight:600;color:var(--text)}
.c-note{font-size:var(--fs-12);color:var(--text-muted);text-align:right}
.sched-list{border-top:1px solid var(--border-subtle)}
.crow{display:grid;grid-template-columns:46px minmax(0,1fr) auto;gap:10px;align-items:center;width:100%;min-height:44px;padding:7px 4px;border:0;border-bottom:1px solid var(--border-subtle);background:transparent;color:var(--text);text-align:left;font:inherit}
.crow:last-child{border-bottom:0}
button.crow{cursor:pointer;transition:background-color .12s var(--ease)}
button.crow:hover:not(:disabled){background:var(--surface-hover)}
button.crow[aria-pressed="true"]{background:var(--accent-subtle)}
button.crow:active{transform:scale(.995)}
button.crow:disabled{opacity:1;cursor:default}
.crow-time{font:500 12px/1.4 var(--font-mono);color:var(--text-muted);font-variant-numeric:tabular-nums}
.crow-body{display:grid;gap:1px;min-width:0}
.crow-body strong{font-size:var(--fs-13);font-weight:600;line-height:1.35}
.crow-body span{font-size:var(--fs-12);line-height:1.4;color:var(--text-muted)}
.chartbox{border-left:1px solid var(--border-subtle);padding-left:14px;min-width:0}
.days{display:flex;align-items:flex-end;gap:4px;height:86px;margin:8px 0 4px}
.daybtn{flex:1;display:flex;flex-direction:column;justify-content:flex-end;gap:4px;min-height:86px;padding:0;border:0;background:transparent;color:var(--text-muted);cursor:pointer;font:500 12px/1 var(--font)}
.daytrack{display:flex;align-items:flex-end;height:64px}
.daybar{display:block;width:100%;height:var(--h);min-height:8px;border-radius:3px;background:var(--main);opacity:.42;transition:opacity .12s var(--ease),background-color .12s var(--ease)}
.daybtn:hover .daybar{opacity:.72}
.daybtn[aria-pressed="true"] .daybar{background:var(--accent);opacity:1}
.daybtn[aria-pressed="true"] .daylabel{color:var(--text);font-weight:600}
.daylabel{font-size:var(--fs-12);line-height:1.2;text-align:center}
.day-detail{font-size:var(--fs-12);line-height:1.45;color:var(--text-muted);margin:0;min-height:3.9em}
.request{margin-top:12px;padding:12px;border-radius:var(--r-md);background:var(--accent-subtle);min-height:224px;display:flex;flex-direction:column;gap:6px}
.req-head{display:flex;align-items:center;justify-content:space-between;gap:10px}
.req-kicker{font:500 12px/1.3 var(--font-mono);color:var(--text-muted);margin:0}
.req-prompt{font-size:var(--fs-13);line-height:1.45;color:var(--text);margin:0;min-height:2.9em}
.req-form{display:grid;gap:8px;margin:0}
.req-form[hidden],.req-desk[hidden]{display:none}
.req-fields{display:grid;grid-template-columns:1fr 1fr 1.3fr;gap:6px}
.req-fields label{display:grid;gap:3px;font-size:var(--fs-12);line-height:1.25;color:var(--text-muted);min-width:0}
.req-fields input{height:44px;min-width:0;padding:0 10px;border-radius:var(--r-sm);border:1px solid var(--border-strong);background:var(--bg);color:var(--text);font-size:var(--fs-13);width:100%}
.req-fields input:focus{outline:2px solid var(--main);outline-offset:1px;border-color:var(--main)}
.req-actions{display:flex;align-items:center;justify-content:space-between;gap:10px;min-height:40px}
.req-actions .btn{min-height:44px;padding:0 16px;font-size:var(--fs-13)}
.req-status{font-size:var(--fs-12);line-height:1.45;color:var(--text-muted);margin:0;min-height:2.9em}
.req-status.err{color:var(--danger)}
.req-status.ok{color:var(--success)}
.req-desk{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;min-height:44px}
.req-desk p{font-size:var(--fs-13);line-height:1.45;color:var(--text);margin:0;max-width:36ch}
.req-desk .btn{min-height:44px;padding:0 16px;font-size:var(--fs-13)}
.console-foot{display:flex;justify-content:space-between;gap:12px;margin-top:12px;padding-top:10px;border-top:1px solid var(--border-subtle);font-size:var(--fs-12);line-height:1.4;color:var(--text-muted)}
.section{padding:76px 0}
.sec-head{max-width:620px}
h2{font-size:var(--fs-38);line-height:1.1;letter-spacing:-.025em;font-weight:600;margin:0 0 16px;text-wrap:balance}
.sec-body{font-size:var(--fs-17);line-height:1.55;color:var(--text-muted);margin:0;text-wrap:pretty}
.rows-sec{background:var(--bg-subtle);border-top:1px solid var(--border-subtle);border-bottom:1px solid var(--border-subtle)}
.rows-grid{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.4fr);gap:56px}
.ruled{list-style:none;margin:0;padding:0;border-top:1px solid var(--border)}
.rule-row{display:grid;grid-template-columns:44px minmax(0,1fr);gap:16px;padding:20px 0;border-bottom:1px solid var(--border)}
.rule-num{font:500 13px/1.5 var(--font-mono);color:var(--main)}
.rule-row h3,.step h3,.mini-panel h3{font-size:var(--fs-17);line-height:1.35;font-weight:600;margin:0 0 6px;letter-spacing:-.01em}
.rule-row p,.step p{font-size:14px;line-height:1.55;color:var(--text-muted);margin:0}
.steps-sec .steps{list-style:none;margin:36px 0 0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px}
.step{padding-top:18px;border-top:1px solid var(--border)}
.step-num{display:block;font:500 13px/1.4 var(--font-mono);color:var(--main);margin-bottom:10px}
.split-sec{background:var(--bg-subtle);border-top:1px solid var(--border-subtle);border-bottom:1px solid var(--border-subtle)}
.split-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:56px;align-items:center}
.checks{list-style:none;margin:22px 0 0;padding:0;display:grid;gap:10px}
.checks li{position:relative;padding-left:26px;font-size:var(--fs-15);line-height:1.5;color:var(--text)}
.checks li::before{content:"";position:absolute;left:0;top:4px;width:14px;height:14px;border-radius:50%;background:var(--accent-subtle);box-shadow:inset 0 0 0 1.5px var(--accent)}
.mini-panel{background:var(--surface);border-radius:var(--r-lg);box-shadow:0 0 0 1px var(--border),var(--shadow);padding:22px;min-width:0}
.mini-panel h3{margin-top:12px;font-size:20px}
.mp-lines{list-style:none;margin:14px 0 0;padding:0;display:grid;gap:9px}
.mp-lines li{display:flex;gap:10px;align-items:baseline;font-size:14px;line-height:1.5;color:var(--text);padding-top:9px;border-top:1px solid var(--border-subtle)}
.mp-foot{font-size:12px;line-height:1.5;color:var(--text-muted);margin:14px 0 0}
.band{background:var(--accent);color:var(--accent-on);padding:64px 0}
.band-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:48px;align-items:start}
.band h2{color:var(--accent-on);margin-bottom:12px}
.band p{font-size:16px;line-height:1.55;margin:0;max-width:44ch}
.band-list{list-style:none;margin:0;padding:0;display:grid;gap:12px}
.band-list li{display:flex;gap:12px;align-items:baseline;font-size:16px;line-height:1.45;padding-bottom:12px;border-bottom:1px solid color-mix(in srgb,var(--accent-on) 24%,transparent)}
.band-list li::before{content:"—";font-weight:600;flex:none}
.faq-wrap{display:grid;grid-template-columns:minmax(0,.75fr) minmax(0,1.25fr);gap:56px;align-items:start}
.faq-list{border-top:1px solid var(--border)}
.faq-item{border-bottom:1px solid var(--border)}
.faq-btn{width:100%;display:flex;align-items:center;justify-content:space-between;gap:20px;min-height:64px;padding:16px 0;border:0;background:transparent;color:var(--text);text-align:left;font-size:16px;line-height:1.4;font-weight:600;cursor:pointer}
.faq-x{flex:none;width:28px;height:28px;display:grid;place-items:center;border-radius:var(--r-pill);background:var(--surface);box-shadow:inset 0 0 0 1px var(--border);color:var(--text-muted);transition:transform .22s var(--ease),color .18s var(--ease)}
.ic{width:14px;height:14px}
.faq-item.open .faq-x{transform:rotate(45deg);color:var(--main)}
.faq-a{display:grid;grid-template-rows:0fr;opacity:0;transition:grid-template-rows .22s var(--ease),opacity .18s var(--ease)}
.faq-item.open .faq-a{grid-template-rows:1fr;opacity:1}
.faq-a-in{overflow:hidden}
.faq-a p{font-size:var(--fs-15);line-height:1.55;color:var(--text-muted);margin:0 0 18px;max-width:62ch}
.cta-sec{background:var(--bg-subtle);border-top:1px solid var(--border-subtle)}
.cta-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,420px);gap:56px;align-items:center}
.cta-form{background:var(--surface);border-radius:var(--r-lg);box-shadow:0 0 0 1px var(--border),var(--shadow);padding:22px;min-width:0}
.field{display:grid;gap:6px;margin-bottom:14px}
.field label{font-size:13px;font-weight:500;color:var(--text)}
.field input{height:46px;padding:0 13px;border-radius:var(--r-sm);border:1px solid var(--border-strong);background:var(--bg);color:var(--text);font-size:var(--fs-15);width:100%}
.field input:hover{border-color:var(--text-faint)}
.field input:focus{outline:2px solid var(--main);outline-offset:1px;border-color:var(--main)}
.cta-form .btn{width:100%}
.form-status{min-height:22px;font-size:13px;line-height:1.45;margin:10px 0 0;color:var(--text-muted)}
.form-status.err{color:var(--danger)}
.form-status.ok{color:var(--success)}
.form-helper{font-size:14px;line-height:1.5;color:var(--text-muted);margin:12px 0 0}
.form-consent{font-size:12px;line-height:1.5;color:var(--text-muted);margin:10px 0 0}
.site-foot{border-top:1px solid var(--border-subtle);padding:36px 0 44px}
.foot-grid{display:flex;flex-wrap:wrap;align-items:flex-start;justify-content:space-between;gap:24px}
.foot-brand{display:flex;align-items:center;gap:9px;min-height:44px;font-weight:600;font-size:var(--fs-16)}
.foot-links{display:flex;flex-wrap:wrap;gap:18px;align-items:center}
.foot-links a{display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:44px;padding:0 6px;font-size:var(--fs-13);color:var(--text-muted);text-decoration:none}
.foot-links a:hover{color:var(--text)}
.foot-note{font-size:12px;line-height:1.55;color:var(--text-muted);margin:20px 0 0;max-width:70ch}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.hero-copy>*,.hero-visual{animation:rise .45s var(--ease) both}
.hero-copy>:nth-child(2){animation-delay:.06s}
.hero-copy>:nth-child(3){animation-delay:.12s}
.hero-visual{animation-delay:.16s}
@media (hover:hover) and (pointer:fine){.nav-links a:hover{color:var(--text)}}
@media (max-width:900px){
  .hero-grid,.rows-grid,.split-grid,.band-grid,.faq-wrap,.cta-grid,.hero--editorial .hero-grid{grid-template-columns:minmax(0,1fr);gap:36px}
  .hero--editorial .hero-copy{display:block}
  .hero--editorial .hero-visual{margin-top:0}
  .steps-sec .steps{grid-template-columns:minmax(0,1fr);gap:20px}
  h1{font-size:42px}
  h2{font-size:30px}
  .lead{font-size:var(--fs-17)}
  .section{padding:56px 0}
  .nav-links{display:none}
  .nav-toggle{display:inline-flex}
  .site-head .nav{gap:12px}
}
@media (max-width:680px){
  .console-grid{grid-template-columns:minmax(0,1fr);gap:12px}
  .chartbox{border-left:0;border-top:1px solid var(--border-subtle);padding-left:0;padding-top:12px}
  .req-fields{grid-template-columns:1fr 1fr}
  .req-fields label:last-child{grid-column:1/-1}
  .request{min-height:338px}
  .crow{grid-template-columns:42px minmax(0,1fr) auto;gap:8px}
  button.crow[aria-pressed="true"]{box-shadow:inset 0 0 0 1px var(--accent)}
}
@media (max-width:560px){
  .wrap{width:min(var(--wrap),100% - 36px)}
  .hero{padding:34px 0 48px}
  h1{font-size:36px}
  .panel{padding:12px}
  .panel-body{min-height:206px}
  .prow{padding:8px 2px}
  .faq-btn{min-height:56px;font-size:var(--fs-15)}
  .band{padding:48px 0}
}
@media (max-width:360px){.wrap{width:min(var(--wrap),100% - 26px)}.prow{align-items:flex-start;flex-wrap:wrap}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}html{scroll-behavior:auto}}
"""

JS = r"""
(function(){
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var toggle = document.querySelector('.nav-toggle');
  var menu = document.getElementById('nav-menu');
  if(toggle && menu){
    toggle.addEventListener('click', function(){
      var open = toggle.getAttribute('aria-expanded') === 'true';
      toggle.setAttribute('aria-expanded', open ? 'false' : 'true');
      menu.classList.toggle('open', !open);
      menu.setAttribute('aria-hidden', open ? 'true' : 'false');
    });
  }
  Array.prototype.forEach.call(document.querySelectorAll('.faq-btn'), function(btn){
    btn.addEventListener('click', function(){
      var item = btn.closest('.faq-item');
      var panel = document.getElementById(btn.getAttribute('aria-controls'));
      var open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', open ? 'false' : 'true');
      item.classList.toggle('open', !open);
      if(panel) panel.setAttribute('aria-hidden', open ? 'true' : 'false');
    });
  });
  Array.prototype.forEach.call(document.querySelectorAll('.tabs'), function(tablist){
    var tabs = Array.prototype.slice.call(tablist.querySelectorAll('[role="tab"]'));
    function select(tab){
      tabs.forEach(function(t){
        var selected = t === tab;
        t.setAttribute('aria-selected', selected ? 'true' : 'false');
        t.tabIndex = selected ? 0 : -1;
        var p = document.getElementById(t.getAttribute('aria-controls'));
        if(p) p.hidden = !selected;
      });
      tab.focus();
    }
    tabs.forEach(function(tab, i){
      tab.addEventListener('click', function(){ select(tab); });
      tab.addEventListener('keydown', function(e){
        if(e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
        e.preventDefault();
        select(tabs[(i + (e.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length]);
      });
    });
  });
  Array.prototype.forEach.call(document.querySelectorAll('.console'), function(panel){
    var req = panel.querySelector('[data-request]');
    var days = Array.prototype.slice.call(panel.querySelectorAll('.daybtn'));
    var detail = panel.querySelector('.day-detail');
    days.forEach(function(btn){
      btn.addEventListener('click', function(){
        days.forEach(function(b){ b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
        if(detail) detail.textContent = btn.getAttribute('data-detail') || '';
      });
    });
    if(!req) return;
    var slots = Array.prototype.slice.call(panel.querySelectorAll('button.crow'));
    var prompt = req.querySelector('[data-req-prompt]');
    var state = req.querySelector('[data-req-state]');
    var form = req.querySelector('#req-form');
    var status = req.querySelector('.req-status');
    var desk = req.querySelector('.req-desk');
    var deskMsg = req.querySelector('[data-desk-msg]');
    var confirmBtn = req.querySelector('[data-confirm-btn]');
    var name = req.querySelector('#req-name');
    var phone = req.querySelector('#req-phone');
    var reason = req.querySelector('#req-reason');
    var selected = null, sent = false, confirmed = false;
    slots.forEach(function(btn){
      btn.addEventListener('click', function(){
        if(sent || confirmed) return;
        selected = btn;
        slots.forEach(function(b){ b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
        prompt.textContent = (req.getAttribute('data-selected-prompt') || 'Request {slot}. Add a name and a phone.').replace('{slot}', btn.getAttribute('data-label') || '');
        status.textContent = ''; status.className = 'req-status';
      });
    });
    form.addEventListener('submit', function(e){
      e.preventDefault();
      if(!selected){
        status.textContent = req.getAttribute('data-pick-first') || 'Pick an open slot first.';
        status.className = 'req-status err';
        if(slots[0]) slots[0].focus();
        return;
      }
      if(!name.value.trim() || !phone.value.trim()){
        status.textContent = req.getAttribute('data-missing') || 'Add a name and a phone number.';
        status.className = 'req-status err';
        (!name.value.trim() ? name : phone).focus();
        return;
      }
      sent = true;
      var rowStatus = selected.querySelector('[data-row-status]');
      if(rowStatus){ rowStatus.textContent = req.getAttribute('data-sent-status') || 'Requested'; rowStatus.className = 'status s-wait'; }
      state.textContent = req.getAttribute('data-sent-state') || 'Requested';
      state.className = 'status s-wait';
      prompt.textContent = req.getAttribute('data-sent-prompt') || 'Request sent to the front desk.';
      form.hidden = true;
      desk.hidden = false;
      deskMsg.textContent = req.getAttribute('data-sent-prompt') || 'Request sent to the front desk.';
      confirmBtn.focus();
    });
    confirmBtn.addEventListener('click', function(){
      if(confirmed) return;
      confirmed = true;
      var rowStatus = selected ? selected.querySelector('[data-row-status]') : null;
      if(rowStatus){ rowStatus.textContent = req.getAttribute('data-confirmed-status') || 'Confirmed'; rowStatus.className = 'status s-ok'; }
      if(selected){
        var typedName = (name.value || '').trim();
        var strongName = selected.querySelector('.crow-body strong');
        if(strongName && typedName) strongName.textContent = typedName;
        selected.disabled = true;
        selected.classList.remove('crow-open');
        selected.setAttribute('aria-pressed', 'false');
      }
      state.textContent = req.getAttribute('data-confirmed-state') || 'Confirmed';
      state.className = 'status s-ok';
      prompt.textContent = req.getAttribute('data-confirmed-prompt') || 'Confirmed. Reminder queued.';
      deskMsg.textContent = req.getAttribute('data-confirmed-prompt') || 'Confirmed. Reminder queued.';
      var note = panel.getAttribute('data-confirm-note');
      var count = panel.querySelector('[data-count]');
      if(note && count) count.textContent = note;
      confirmBtn.hidden = true;
    });
  });
  var form = document.getElementById('cta-form');
  if(form){
    var email = form.querySelector('#cta-email');
    var status = document.getElementById('cta-status');
    function setStatus(text, cls){ status.textContent = text; status.className = 'form-status' + (cls ? ' ' + cls : ''); }
    form.addEventListener('submit', function(e){
      e.preventDefault();
      var value = (email.value || '').trim();
      if(!value){ setStatus('Enter your email so we can send the booking link.', 'err'); email.focus(); return; }
      if(!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(value)){ setStatus('That email is missing an @ or a domain. Check it and try again.', 'err'); email.focus(); return; }
      setStatus('Request received. This demo does not send mail or store the address.', 'ok');
    });
    email.addEventListener('input', function(){ if(status.classList.contains('err')) setStatus(''); });
  }
})();
"""


def compile_page(spec: dict) -> str:
    p = build(spec["main"])
    font = spec.get("font", "Instrument Sans")
    font_q = FONT_FAMILIES[font]
    mode = spec.get("mode", "system")
    theme_attr = f' data-theme="{mode}"' if mode in ("dark", "light") else ""
    brand = esc(spec["brand"])
    glyph = spec["glyph"]
    glyph_path = GLYPHS[glyph]
    fav_raw = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
        f'<rect width="24" height="24" rx="6" fill="{spec["main"]}"/>'
        f'<g transform="translate(3 3) scale(.75)" fill="#ffffff">{glyph_path.replace("currentColor", "#ffffff")}</g></svg>'
    )
    fav_svg = quote(fav_raw, safe="")
    hero_html = render_hero(spec, "how")
    secs_html = []
    nav_items = []
    for i, s in enumerate(spec["sections"], 1):
        sid, html_part = render_section(s, i)
        secs_html.append(html_part)
        if s["type"] == "rows":
            nav_items.append((f"#{sid}", "Why"))
        elif s["type"] == "steps":
            nav_items.append((f"#{sid}", "Process"))
        elif s["type"] == "split":
            nav_items.append((f"#{sid}", "Details"))
        elif s["type"] == "band":
            nav_items.append((f"#{sid}", "Principles"))
        elif s["type"] == "faq":
            nav_items.append((f"#{sid}", "FAQ"))
    cta = next((s for s in spec["sections"] if s["type"] == "cta"), {})
    nav_links = "".join(f'<a href="{href}">{label}</a>' for href, label in nav_items[:4])
    menu_links = nav_links + f'<a class="nav-menu-cta" href="#start">{esc(cta.get("action", "Get started"))}</a>'
    footer_links = "".join(f'<a href="{href}">{label}</a>' for href, label in nav_items[:4]) + '<a href="#start">Start</a>'
    foot = spec.get("footer", {})
    foot_note = esc(foot.get("note", "Illustrative interface demo. No form submission is sent or stored."))
    title = esc(spec.get("title") or f'{spec["brand"]} - {spec["hero"]["headline"]}')
    desc = esc(spec.get("description") or spec["hero"]["lead"])
    meta = (f'<meta name="description" content="{desc}">\n'
            f'<meta name="theme-color" content="{spec["main"]}">\n'
            f'<link rel="icon" href="data:image/svg+xml,{fav_svg}">')
    head = (
        '<!doctype html>\n<html lang="en"' + theme_attr + '>\n<head>\n'
        '<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<title>{title}</title>\n{meta}\n'
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        f'<link href="https://fonts.googleapis.com/css2?family={font_q}&amp;display=swap" rel="stylesheet">\n'
        '<style>\n' + palette_css(p) + '\n' +
        ':root{color-scheme:light dark;--font:"' + font + '",ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;'
        '--font-mono:ui-monospace,SFMono-Regular,Menlo,monospace;--r-sm:16px;--r-md:16px;--r-lg:16px;--r-pill:16px;'
        '--fs-12:12px;--fs-13:13px;--fs-14:14px;--fs-15:15px;--fs-16:16px;--fs-17:17px;--fs-18:18px;--fs-20:20px;'
        '--fs-30:30px;--fs-36:36px;--fs-38:38px;--fs-42:42px;--fs-58:58px;'
        '--ease:cubic-bezier(.2,.7,.2,1);--wrap:1160px;--shadow:0 1px 2px rgba(0,0,0,.08),0 12px 32px rgba(0,0,0,.10)}'
        + CSS + '\n</style>\n</head>\n')
    header = (
        '<body>\n<a class="skip" href="#main">Skip to content</a>\n'
        '<header class="site-head"><div class="wrap nav">'
        f'<a class="brand" href="#top">{glyph_svg(glyph)}<span>{brand}</span></a>'
        f'<nav class="nav-links" aria-label="Primary">{nav_links}</nav>'
        f'<a class="btn btn-primary btn-sm nav-cta" href="#start">{esc(cta.get("action", "Get started"))}</a>'
        '<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="nav-menu" aria-label="Menu">'
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
        '</button></div>'
        f'<div class="nav-menu" id="nav-menu" aria-hidden="true"><div class="nav-menu-in"><ul>{menu_links}</ul></div></div></header>\n'
    )
    footer = (
        '<footer class="site-foot"><div class="wrap">'
        '<div class="foot-grid">'
        f'<a class="foot-brand" href="#top">{glyph_svg(glyph)}<span>{brand}</span></a>'
        f'<nav class="foot-links" aria-label="Footer">{footer_links}</nav>'
        '</div>'
        f'<p class="foot-note">{foot_note}</p>'
        '</div></footer>\n'
        '<script>\n' + JS + '\n</script>\n</body>\n</html>\n'
    )
    # Hero is inside <main>; the primary CTA anchor id "start" sits on the cta section.
    body = '<main id="main">\n' + hero_html + '\n' + '\n'.join(secs_html) + '\n</main>\n'
    return head + header + body + footer


SCHEMA = {
    "brand": "Clinicly",
    "glyph": "leaf|bolt|wave|node|check|sun|cross",
    "main": "#2563EB",
    "mode": "dark|light|system",
    "font": "Instrument Sans|Manrope|DM Sans|Bricolage Grotesque|Plus Jakarta Sans|Geist|Inter Tight",
    "composition": {"hero": "split|product-first|centered|editorial"},
    "hero": {
        "kicker": "Clinic booking",
        "headline": "3-7 word headline",
        "lead": "What it is and who it is for.",
        "cta": "Book a visit",
        "secondary": "See how it works",
        "panel": {
            "meta": "Today at the clinic",
            "title": "Schedule overview",
            "badge": "Open",
            "schedule": {"title": "Today's schedule", "note": "2 open, 3 confirmed", "confirmNote": "1 open, 4 confirmed",
                "rows": [{"time": "08:40", "name": "Priya N.", "meta": "Annual check", "status": "Confirmed", "tone": "ok"},
                         {"time": "09:20", "name": "Open", "meta": "30 min", "status": "Open", "tone": "wait", "open": True}]},
            "chart": {"label": "Open slots this week", "note": "From the calendar", "selected": 0,
                "days": [{"label": "Mon", "value": 3, "detail": "Monday has 3 openings."}]},
            "request": {"prompt": "Pick an open slot.", "action": "Send request", "confirmAction": "Confirm visit"},
            "footer": "Illustrative data",
        },
    },
    "sections": [
        {"type": "rows|steps", "title": "Section", "items": [{"title": "Row", "body": "Explanation."}]},
        {"type": "faq", "title": "Questions", "items": [{"q": "Question?", "a": "Answer."}]},
        {"type": "cta", "title": "Closing title", "body": "Copy.", "action": "Request a visit"},
    ],
    "style": {"subject": "Product", "audience": "Users", "job": "Job", "adjectives": ["precise", "calm"],
              "avoid": ["purple gradients"], "hero": "Why this hero", "genre": "quiet", "signature": "Move",
              "differentiator": "One idea only this subject fits (optional)",
              "fiveSecond": "What a visitor must see or do within 5 seconds (optional; five_second alias)",
              "facts": [{"fact": "Roasted every Tuesday", "source": "page footer", "where": "hero headline"}],
              "retention": "none|habit|social|combined (default none)"},
    "footer": {"note": "Illustrative demo note."},
}


def _collect_facts(spec: dict) -> list[dict]:
    st = spec.get("style") if isinstance(spec.get("style"), dict) else {}
    buckets = [spec.get("facts"), st.get("facts")]
    out: list[dict] = []
    seen: set[tuple[str, str, str]] = set()
    for raw in buckets:
        if not isinstance(raw, list):
            continue
        for item in raw:
            if not isinstance(item, dict):
                continue
            fact = str(item.get("fact") or "").strip()
            source = str(item.get("source") or "").strip()
            where = str(item.get("where") or "").strip()
            key = (fact, source, where)
            if not fact or key in seen:
                continue
            seen.add(key)
            out.append({"fact": fact, "source": source, "where": where})
    return out


def _md_cell(value: str) -> str:
    return " ".join(str(value).split()).replace("|", "\\|") or "—"


def render_style(spec: dict) -> str:
    st = spec.get("style") or {}
    h = spec["hero"]
    comp = (spec.get("composition") or {}).get("hero", "split")
    secs = spec.get("sections", [])
    kinds = ", ".join(s.get("type", "?") for s in secs)
    rhythm_types = sorted({s.get("type", "?") for s in secs})
    signature = st.get("signature") or "one subject-specific moment"
    retention = st.get("retention")
    retention = retention.strip().lower() if isinstance(retention, str) and retention.strip().lower() in RETENTION_STANCES else "none"
    mode = spec.get("mode", "system")
    font = spec.get("font", "Instrument Sans")
    subject = st.get("subject") or spec["brand"]
    audience = st.get("audience") or "Product users"
    job = (st.get("job") or h.get("lead", "") or "do the job").rstrip(".")
    adjectives = ", ".join(st.get("adjectives") or []) or "precise, calm"
    visual_direction = st.get("visualDirection") or st.get("visual_direction") or f"{adjectives} — one committed surface and one signature move from the brief"
    category_conventions = st.get("categoryConventions") or "real product evidence and the listed facts; no stock-people imagery; illustrative data marked in the footer"
    colour_mode = "tonal" if str(st.get("colourMode") or st.get("colour_mode") or "").lower() == "tonal" else "golden-angle"
    content_object = st.get("contentObject") or "the listed facts drive the hero proof, a ruled evidence row and the closing CTA copy"
    lines = [
        "# STYLE.md",
        "## Product",
        f"Subject: {subject}; audience: {audience}; job: {job}. Chosen from the brief; no preset style family. Illustrative demo data only; no invented stats, logos or testimonials.",
    ]
    differentiator = st.get("differentiator")
    if isinstance(differentiator, str) and differentiator.strip():
        lines.append(f"Differentiator: {differentiator.strip()}")
    five = st.get("fiveSecond") if st.get("fiveSecond") is not None else st.get("five_second")
    if isinstance(five, str) and five.strip():
        lines.append(f"Visitor 5-second job: {five.strip()}")
    retain_extra = []
    if retention in ("habit", "social", "combined"):
        for key, label in (("naturalReturn", "Natural return moment"), ("payoffMoment", "Payoff moment"), ("peakEnd", "Peak-end ending")):
            val = st.get(key)
            retain_extra.append(f"- {label}: {val.strip() if isinstance(val, str) and val.strip() else '—'}")
    lines += [
        f"Style: {', '.join(st.get('adjectives') or []) or 'precise, calm'}; avoid: {', '.join(st.get('avoid') or []) or 'none stated'}",
        f"Visual direction: {visual_direction}",
        f"Category conventions: {category_conventions}",
        f"Retention stance: {retention}",
    ] + retain_extra + [
        "## Stack",
        f"HTML + CSS/JS compiled landing (scaffold.py, palette.py tokens); verify: scaffold.py --verify; desktop 1440×900 + mobile 390×844; comfortable font scale; {mode} mode via prefers-color-scheme/tokens.",
        "## Composition plan",
        f"- Hero family: {comp} — {st.get('hero') or 'chosen from the brief'}",
        f"- Argument order: {kinds}",
        f"- Section rhythm: {len(rhythm_types)} layouts across {len(secs)} sections ({', '.join(rhythm_types)})",
        "- Shell: sticky nav, centered wrap, hero panel proof, closing CTA + footer note",
        f"- Signature move: {signature}",
        f"- Content object → layout: {content_object}",
        "## Tokens",
        f"Main {spec['main']}; accent/tone-light/tone-dark derive from palette.py; mode {mode}; font {font}; glyph {spec['glyph']}.",
        f"Colour mode: {colour_mode}",
        "## Style lock",
        "Spacing 4-48px; 5 UI sizes + up to 3 display; weights 400/500/600; ≤4 radii; hairline/elevation per palette tokens; state-only motion with reduced-motion fallback.",
        "## Decisions log",
        "| Decision | Options (recommended marked) | Tradeoffs (UX / risk / cost / technical) | Stakes (decide carefully / clear answer / low-stakes) | Chosen | Why others lost |",
        "|---|---|---|---|---|---|",
        "| Stack | HTML + CSS/JS compiled landing (recommended); hand-authored bespoke | fast and consistent vs full control | clear answer | HTML + CSS/JS compiled landing | bespoke not needed for this standard landing |",
        "## Open decisions",
        "none",
        "## Terms",
        "not applicable",
    ]
    facts = _collect_facts(spec)
    if facts:
        lines += [
            "",
            "## Real facts",
            "| Fact | Source | Where it lands |",
            "|---|---|---|",
        ]
        for f in facts:
            lines.append("| " + " | ".join(_md_cell(f[k]) for k in ("fact", "source", "where")) + " |")
        lines += [
            "",
            "Copy contract: use only the facts above; no invented reviews, statistics or awards.",
        ]
    return "\n".join(lines) + "\n"


def run_verify(page: Path, scheme: str, out_dir: str, style_path: Path | None = None, new_style: bool = True) -> bool:
    ok = True
    lint = subprocess.run([sys.executable, str(HERE / "design_lint.py"), str(page)], text=True, capture_output=True)
    sys.stdout.write(lint.stdout)
    sys.stderr.write(lint.stderr)
    if lint.returncode != 0:
        ok = False
    if style_path is not None:
        plan_cmd = [sys.executable, str(HERE / "plan_check.py"), str(style_path)]
        if new_style:
            plan_cmd.append("--new")
        plan = subprocess.run(plan_cmd, text=True, capture_output=True)
        sys.stdout.write(plan.stdout)
        sys.stderr.write(plan.stderr)
        if plan.returncode != 0:
            ok = False
    bun = shutil.which("bun")
    if bun:
        chk = subprocess.run([bun, str(HERE / "check.mjs"), str(page), "--scheme", scheme, "--out", out_dir], text=True, capture_output=True)
        sys.stdout.write(chk.stdout)
        sys.stderr.write(chk.stderr)
        if chk.returncode != 0:
            ok = False
    else:
        print("verify: bun not found; skipped check.mjs (install Bun to run Chrome checks)")
    print("verify: OK" if ok else "verify: FAILED — fix the output above and recompile")
    return not ok


def main() -> int:
    ap = argparse.ArgumentParser(description="Compile a landing page from a JSON spec and palette tokens.")
    ap.add_argument("spec", nargs="?", help="JSON spec file, or - for stdin")
    ap.add_argument("--out", "-o", help="Output HTML path (omit or '-' for stdout)")
    ap.add_argument("--schema", action="store_true", help="Print the JSON schema and section types")
    ap.add_argument("--check", action="store_true", help="Validate the spec only")
    ap.add_argument("--style-out", help="Write a compact STYLE.md derived from the spec if absent (an existing STYLE.md is kept and validated)")
    ap.add_argument("--verify", action="store_true", help="After --out, run design_lint.py, check.mjs and plan_check.py")
    ap.add_argument("--verify-out", default="/tmp/ui-check", help="Screenshot directory for --verify")
    ap.add_argument("--scheme", choices=("dark", "light"), help="Scheme for --verify (default: spec mode)")
    a = ap.parse_args()
    if a.schema:
        print(json.dumps(SCHEMA, separators=(",", ":")))
        print("Section types: rows, steps, faq, cta (one cta, 1-4 others); split{type,title,body,bullets,panel{kicker,badge,title,lines,footer}}; band{type,title,body,points}. Hero families: split, product-first, centered, editorial. Optional: panel.tabs[{label,rows}] instead of schedule; chart.bars instead of days; cta helper/consent; style keys fill STYLE.md.")
        print("Optional direction/facts: style.differentiator (<=160 chars), style.fiveSecond (or five_second, <=160 chars), facts as a top-level list or style.facts: [{fact, source, where?}], style.retention (none|habit|social|combined, default none); rendered into STYLE.md when --style-out is given.")
        print("Request is optional (defaults fill it; pass false to omit, or override keys): kicker,prompt,idleState,selectedPrompt,pickFirst,missing,nameLabel,phoneLabel,reasonLabel,namePlaceholder,phonePlaceholder,reasonPlaceholder,action,sentState,sentStatus,sentPrompt,confirmAction,confirmedState,confirmedStatus,confirmedPrompt.")
        print("Compile + write style + verify in one command: python3 scripts/scaffold.py page.json --out page.html --style-out STYLE.md --verify")
        return 0
    if not a.spec:
        ap.print_help()
        return 2
    raw = sys.stdin.read() if a.spec == "-" else Path(a.spec).read_text(encoding="utf-8")
    try:
        spec = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"error: invalid JSON: {e}", file=sys.stderr)
        return 2
    errs = validate(spec)
    if errs:
        print("error: spec is not ready:", file=sys.stderr)
        for e in errs:
            print(f"  - {e}", file=sys.stderr)
        return 2
    if a.verify:
        st = spec.get("style") if isinstance(spec.get("style"), dict) else {}
        missing = [k for k in ("subject", "audience", "job") if not str(st.get(k) or "").strip()]
        if not isinstance(st.get("adjectives"), list) or not [x for x in st.get("adjectives") if str(x).strip()]:
            missing.append("adjectives")
        if missing:
            print("error: --verify requires the gate answers in spec.style: " + ", ".join(missing) + " (see STYLE.template.md)", file=sys.stderr)
            return 2
    if a.check:
        print("spec ok")
        return 0
    out_html = compile_page(spec)
    if a.out and a.out != "-":
        out_path = Path(a.out)
        out_path.write_text(out_html, encoding="utf-8")
        print(f"compiled {a.out} ({len(out_html.encode('utf-8'))} bytes)")
    else:
        out_path = None
        sys.stdout.write(out_html)
    style_path = Path(a.style_out) if a.style_out else None
    style_is_new = False
    if style_path is not None:
        if style_path.exists():
            print(f"kept existing {a.style_out} (STYLE.md is not overwritten; edit or delete it to regenerate)")
        else:
            style_path.write_text(render_style(spec), encoding="utf-8")
            style_is_new = True
            print(f"wrote {a.style_out}")
    if a.verify:
        if out_path is None:
            print("error: --verify requires --out <page.html>", file=sys.stderr)
            return 2
        tmp_style = None
        if style_path is None:
            tmp = tempfile.NamedTemporaryFile("w", suffix=".md", prefix="style-", delete=False, encoding="utf-8")
            tmp.write(render_style(spec))
            tmp.close()
            tmp_style = Path(tmp.name)
            style_path = tmp_style
            style_is_new = True
        try:
            failures = run_verify(out_path, a.scheme or (spec.get("mode") if spec.get("mode") in ("dark", "light") else "dark"), a.verify_out, style_path, style_is_new)
        finally:
            if tmp_style is not None:
                tmp_style.unlink(missing_ok=True)
        return 1 if failures else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
