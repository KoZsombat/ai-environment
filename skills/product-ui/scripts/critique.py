#!/usr/bin/env python3
"""product-ui critique: deterministic visual proxy scorecard from check.mjs --json.

Usage:
  python3 scripts/critique.py --check check.json [--lint lint.json] [--out critique.md]

Reads measured proxies (CTA counts, sections, type sizes, heading order,
first-viewport density, motion count, hard/report finding counts) and optional
design_lint.py --json counts. It never assigns a taste score: automated proxies
are measurements, not judgment; the host/user makes the visual call.

Stdlib only. Exit 0 on success, 2 on missing/unreadable/invalid input.
"""
import argparse
import json
import os
import sys


def read_json(path, what):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except FileNotFoundError:
        print(f"critique: {what} file not found: {path}", file=sys.stderr)
        sys.exit(2)
    except OSError as exc:
        print(f"critique: cannot read {what} {path}: {exc}", file=sys.stderr)
        sys.exit(2)
    except json.JSONDecodeError as exc:
        print(f"critique: {what} {path} is not valid JSON: {exc}", file=sys.stderr)
        sys.exit(2)
    return data


def load_check(path):
    data = read_json(path, "check")
    viewports = None
    if isinstance(data, list):
        viewports = data
        data = {"viewports": viewports}
    elif isinstance(data, dict):
        viewports = data.get("viewports")
        if viewports is None:
            results = data.get("results")
            if isinstance(results, dict):
                viewports = [dict(v, name=v.get("name", k)) if isinstance(v, dict) else v for k, v in results.items()]
                data = dict(data, viewports=viewports)
            elif isinstance(results, list):
                viewports = results
                data = dict(data, viewports=viewports)
    if not isinstance(viewports, list) or not viewports:
        print(f"critique: {path} has no viewports array from check.mjs --json", file=sys.stderr)
        sys.exit(2)
    for i, vp in enumerate(viewports):
        if not isinstance(vp, dict):
            print(f"critique: {path} viewports[{i}] is not an object", file=sys.stderr)
            sys.exit(2)
    return data


def load_lint(path):
    data = read_json(path, "lint")
    findings = None
    fails = warns = None
    if isinstance(data, dict):
        findings = data.get("findings")
        if isinstance(data.get("fail"), int):
            fails = data["fail"]
        if isinstance(data.get("warn"), int):
            warns = data["warn"]
    elif isinstance(data, list):
        findings = data
    else:
        print(f"critique: {path} is not design_lint.py JSON (expected object or findings list)", file=sys.stderr)
        sys.exit(2)
    if findings is not None and not isinstance(findings, list):
        print(f"critique: {path} findings is not a list", file=sys.stderr)
        sys.exit(2)
    if findings is not None:
        if fails is None:
            fails = sum(1 for o in findings if isinstance(o, dict) and o.get("severity") == "fail")
        if warns is None:
            warns = sum(1 for o in findings if isinstance(o, dict) and o.get("severity") == "warn")
    if fails is None:
        fails = 0
    if warns is None:
        warns = 0
    return {"files": data.get("files") if isinstance(data, dict) else None, "fail": fails, "warn": warns, "findings": findings or []}


def fmt_num(value, fallback="n/a"):
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, (int, float)):
        return str(value)
    return fallback


def render_viewport(vp, index):
    name = vp.get("name", f"viewport-{index + 1}")
    width = vp.get("width", "?")
    height = vp.get("height", "?")
    scheme = vp.get("scheme", "?")
    metrics = vp.get("metrics") if isinstance(vp.get("metrics"), dict) else {}
    hard = vp.get("hard") if isinstance(vp.get("hard"), list) else []
    report = vp.get("report") if isinstance(vp.get("report"), list) else []

    ctas = metrics.get("ctas") if isinstance(metrics.get("ctas"), dict) else {}
    primary = fmt_num(ctas.get("primary", 0))
    secondary = fmt_num(ctas.get("secondary", 0))
    sections = fmt_num(metrics.get("sections", 0))

    sizes = metrics.get("unique_type_sizes") if isinstance(metrics.get("unique_type_sizes"), list) else []
    size_text = ", ".join(fmt_num(s) for s in sizes) if sizes else "none measured"
    headings = metrics.get("headings") if isinstance(metrics.get("headings"), list) else []
    if headings:
        order_parts = []
        for h in headings:
            if not isinstance(h, dict):
                continue
            level = fmt_num(h.get("level"))
            text = " ".join(str(h.get("text", "")).split())
            if len(text) > 48:
                text = text[:47] + "..."
            order_parts.append(f"h{level} \u201c{text}\u201d" if text else f"h{level}")
        heading_order = " \u2192 ".join(order_parts) if order_parts else "none measured"
    else:
        heading_order = "none measured"
    heading_count = fmt_num(metrics.get("heading_count", len(headings)))

    density = fmt_num(metrics.get("first_viewport_density", 0))
    motion = fmt_num(metrics.get("motion_count", 0))

    lines = [
        f"### {name} \u2014 {width}x{height} ({scheme})",
        "",
        "| Measured proxy | Value |",
        "| --- | --- |",
        f"| Primary CTAs in first viewport | {primary} |",
        f"| Secondary CTAs in first viewport | {secondary} |",
        f"| Sections | {sections} |",
        f"| Unique type sizes (px) | {len(sizes)} distinct: {size_text} |",
        f"| Headings | {heading_count}: {heading_order} |",
        f"| First-viewport density proxy | {density} visible elements in the fold |",
        f"| Motion count | {motion} elements with effective animation/transition |",
        f"| Hard findings | {len(hard)} |",
        f"| Report-only findings | {len(report)} |",
        "",
    ]
    if hard:
        lines.append("Hard findings:")
        lines += [f"- {str(item)}" for item in hard]
        lines.append("")
    else:
        lines.append("Hard findings: none.")
        lines.append("")
    if report:
        lines.append("Report-only findings (heuristics, not hard failures):")
        lines += [f"- {str(item)}" for item in report]
        lines.append("")
    else:
        lines.append("Report-only findings: none.")
        lines.append("")
    return lines


def render(check, lint):
    data = check
    viewports = data.get("viewports", [])
    total_hard = sum(len(v.get("hard", []) or []) if isinstance(v.get("hard"), list) else 0 for v in viewports)
    total_report = sum(len(v.get("report", []) or []) if isinstance(v.get("report"), list) else 0 for v in viewports)
    lines = [
        "# Visual proxy scorecard (measured proxies, not a taste score)",
        "",
        "Deterministic measurements from `check.mjs --json`"
        + (" and `design_lint.py --json`" if lint is not None else "")
        + ". These numbers describe structure, density and motion only; they do not judge look, feel or distinctiveness. "
        "No taste score is assigned here \u2014 the host/user makes the visual judgment from the captures.",
        "",
        "## Summary",
        "",
        f"- Viewports measured: {len(viewports)} ({data.get('scheme', 'n/a')} scheme)",
        f"- Hard findings: {total_hard} (floor checks; must be 0)",
        f"- Report-only findings: {total_report} (heuristic hints; judgment call)",
        f"- Frames captured: {len(data.get('frames', []) or [])}",
    ]
    states = data.get("states") if isinstance(data.get("states"), list) else []
    flows = data.get("flows") if isinstance(data.get("flows"), list) else []
    if states:
        lines.append(f"- States probed: {len(states)} ({sum(1 for s in states if isinstance(s, dict) and s.get('ok'))} ok)")
    if flows:
        lines.append(f"- Flows run: {len(flows)} ({sum(1 for f in flows if isinstance(f, dict) and f.get('ok'))} ok)")
    if lint is not None:
        lines.append(f"- Lint: {lint['fail']} fail, {lint['warn']} warn" + (f" across {lint['files']} file(s)" if lint.get("files") is not None else ""))
    else:
        lines.append("- Lint: not provided (`--lint <lint.json>` optional)")
    lines.append("")

    lines += ["## Viewport proxies", ""]
    for i, vp in enumerate(viewports):
        lines += render_viewport(vp, i)

    if lint is not None:
        lines += ["## Lint counts", "", f"- Fail: {lint['fail']}", f"- Warn: {lint['warn']}"]
        if lint.get("files") is not None:
            lines.append(f"- Files scanned: {lint['files']}")
        findings = lint.get("findings") or []
        if findings:
            lines.append("")
            lines.append("Findings:")
            for o in findings:
                if isinstance(o, dict):
                    rule = o.get("rule", "?")
                    sev = o.get("severity", "?")
                    msg = o.get("message", "")
                    where = f"{o.get('file', '?')}:{o.get('line', '?')}"
                    lines.append(f"- [{sev}] {rule} {where}: {msg}")
                else:
                    lines.append(f"- {o}")
        lines.append("")

    lines += [
        "## Judgment",
        "",
        "These proxies are not taste. Open the captured 1440/390/320/200% screenshots and motion frames yourself, "
        "score the rubric in `references/critique.md`, fix the two worst problems, and record `Critique:` in `DESIGN.md`.",
        "",
    ]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description="Emit deterministic visual proxy scorecard from check.mjs --json (never a taste score).")
    ap.add_argument("--check", required=True, help="JSON report written by check.mjs --json <path>")
    ap.add_argument("--lint", help="optional design_lint.py --json output")
    ap.add_argument("--out", help="write the markdown scorecard to this file (stdout is always printed)")
    a = ap.parse_args()

    check = load_check(a.check)
    lint = load_lint(a.lint) if a.lint else None
    markdown = render(check, lint)
    print(markdown)

    if a.out:
        try:
            parent = os.path.dirname(os.path.abspath(a.out))
            os.makedirs(parent, exist_ok=True)
            with open(a.out, "w", encoding="utf-8") as fh:
                fh.write(markdown)
                if not markdown.endswith("\n"):
                    fh.write("\n")
        except OSError as exc:
            print(f"critique: cannot write {a.out}: {exc}", file=sys.stderr)
            sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
