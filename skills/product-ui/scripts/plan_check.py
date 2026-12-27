#!/usr/bin/env python3
"""Check a STYLE.md profile for the required sections before markup/verify.

Usage:
  python3 plan_check.py STYLE.md            # minimal required sections
  python3 plan_check.py STYLE.md --new      # also Stack, Decisions log, Open decisions, Terms
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

RETENTION = ("none", "habit", "social", "combined")
DEFAULT_SECTIONS = ("Product", "Composition plan", "Tokens", "Style lock")
NEW_SECTIONS = ("Stack", "Decisions log", "Open decisions", "Terms")
PLAN_BULLETS = (
    ("Hero family", re.compile(r"\bhero\s+family\b", re.I)),
    ("Argument order", re.compile(r"\bargument\s+order\b", re.I)),
    ("Section rhythm", re.compile(r"\bsection\s+rhythm\b", re.I)),
    ("Shell", re.compile(r"\bshell\b", re.I)),
    ("Signature move", re.compile(r"\bsignature\s+move\b", re.I)),
    ("Content object", re.compile(r"\bcontent\s+objects?\b", re.I)),
)
HEADING_RE = re.compile(r"^##\s+(.+?)\s*$")
BULLET_RE = re.compile(r"^\s*[-*+]\s+(.+?)\s*$")
RETENTION_RE = re.compile(
    r"^\s*(?:[-*+]\s+)?(?:\*\*)?Retention\s+stance(?:\s*\([^)]*\))?(?:\*\*)?\s*:\s*(.+?)\s*$",
    re.I,
)
NEW_FIELD_RES = (
    ("Conversion goal", re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?Conversion\s+goal(?:\s*\([^)]*\))?(?:\*\*)?\s*:\s*(.+?)\s*$", re.I)),
    ("Colour mode", re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?Colour\s+mode(?:\*\*)?\s*:\s*(.+?)\s*$", re.I)),
    ("Visual direction", re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?Visual\s+direction(?:\*\*)?\s*:\s*(.+?)\s*$", re.I)),
    ("Category conventions", re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?Category\s+(?:trust\s+)?conventions(?:\*\*)?\s*:\s*(.+?)\s*$", re.I)),
)
RETURN_FIELD_RES = (
    ("Natural return moment", re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?Natural\s+return\s+moment(?:\*\*)?\s*:\s*(.+?)\s*$", re.I)),
    ("Payoff moment", re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?Payoff\s+moment(?:\*\*)?\s*:\s*(.+?)\s*$", re.I)),
    ("Peak-end ending", re.compile(r"^\s*(?:[-*+]\s+)?(?:\*\*)?Peak-?end(?:\s+ending)?(?:\*\*)?\s*:\s*(.+?)\s*$", re.I)),
)
PLACEHOLDERS = ("", "—", "-", "...", "…", "tbd", "todo", "none", "n/a", "not applicable")
SEPARATOR_CELL_RE = re.compile(r"^:?-+:?$")


def normalise_heading(raw: str) -> str:
    name = re.sub(r"\s*\([^)]*\)\s*$", "", raw).strip()
    return name.strip("*_`").lower()


def parse_sections(text: str) -> dict:
    sections: dict = {}
    current = None
    for line in text.splitlines():
        m = HEADING_RE.match(line)
        if m:
            current = sections.setdefault(normalise_heading(m.group(1)), [])
            continue
        if current is not None:
            current.append(line)
    return sections


def has_content(lines: list[str]) -> bool:
    return any(line.strip() and not re.fullmatch(r"[-*_]{3,}", line.strip()) for line in lines)


def decision_table_problem(lines: list[str]) -> str:
    rows = []
    for line in lines:
        s = line.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if any(c for c in cells) and all(
            (not c) or SEPARATOR_CELL_RE.fullmatch(c.replace(" ", "")) for c in cells
        ):
            continue
        rows.append(cells)
    if len(rows) < 2:
        return "## Decisions log needs a table with a header and at least one decision row"
    for cells in rows[1:]:
        if any(c and c not in ("—", "-", "…", "...") for c in cells):
            return ""
    return "## Decisions log has a header but no filled decision row"


def retention_problem(text: str) -> str:
    raw_values = []
    for line in text.splitlines():
        m = RETENTION_RE.match(line)
        if m:
            raw_values.append(m.group(1).strip())
    if not raw_values:
        return "missing Retention stance: line (use none | habit | social | combined)"
    for raw in raw_values:
        value = raw.strip("*` ").lower()
        if "|" in value:
            continue
        token = re.split(r"[\s—–,;:(/]", value, maxsplit=1)[0]
        if token in RETENTION:
            return ""
    return f"invalid Retention stance: {raw_values[0]!r} (use none | habit | social | combined)"


def retention_stances(text: str) -> list[str]:
    stances = []
    for line in text.splitlines():
        m = RETENTION_RE.match(line)
        if not m:
            continue
        value = m.group(1).strip("*` ").lower()
        if "|" in value:
            continue
        token = re.split(r"[\s—–,;:(/]", value, maxsplit=1)[0]
        if token in RETENTION:
            stances.append(token)
    return stances


def return_moment_problems(text: str) -> list[str]:
    if not any(s in ("habit", "social", "combined") for s in retention_stances(text)):
        return []
    errors = []
    for label, rx in RETURN_FIELD_RES:
        values = [m.group(1).strip() for line in text.splitlines() for m in [rx.match(line)] if m]
        if not values or values[0].lower() in PLACEHOLDERS:
            errors.append(f"missing {label}: line (required for habit/social/combined; name the real moment, not a placeholder)")
    return errors


def check(path: Path, is_new: bool) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"missing file: {path}"]
    text = path.read_text(encoding="utf-8")
    sections = parse_sections(text)

    for name in DEFAULT_SECTIONS:
        key = name.lower()
        if key not in sections:
            errors.append(f"missing section: ## {name}")
        elif not has_content(sections[key]):
            errors.append(f"empty section: ## {name}")

    comp = sections.get("composition plan", [])
    bullets = [m.group(1) for line in comp for m in [BULLET_RE.match(line)] if m]
    for label, pattern in PLAN_BULLETS:
        if not any(pattern.search(b) for b in bullets):
            errors.append(f"## Composition plan is missing the '{label}' bullet")

    stance = retention_problem(text)
    if stance:
        errors.append(stance)
    errors.extend(return_moment_problems(text))

    if is_new:
        for name in NEW_SECTIONS:
            key = name.lower()
            if key not in sections:
                errors.append(f"missing section: ## {name} (required for new work)")
            elif not has_content(sections[key]):
                errors.append(f"empty section: ## {name} (required for new work)")
        decisions = sections.get("decisions log")
        if decisions and has_content(decisions):
            problem = decision_table_problem(decisions)
            if problem:
                errors.append(problem)
        for label, rx in NEW_FIELD_RES:
            values = [m.group(1).strip() for line in text.splitlines() for m in [rx.match(line)] if m]
            values = [v for v in values if v and v.lower() not in PLACEHOLDERS]
            if not values:
                errors.append(f"missing {label}: line")
            elif label == "Colour mode":
                ok_modes = ("golden-angle", "tonal")
                if not any(any(tok in v.lower() for tok in ok_modes) for v in values):
                    errors.append(f"invalid Colour mode: {values[0]!r} (use golden-angle | tonal)")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser(description="Check a STYLE.md profile for required sections.")
    ap.add_argument("style", help="Path to STYLE.md")
    ap.add_argument("--new", action="store_true", help="Also require Stack, Decisions log, Open decisions, Terms")
    a = ap.parse_args()
    errors = check(Path(a.style), a.new)
    if errors:
        for e in errors:
            print(f"plan_check: {e}")
        print(f"plan_check: FAILED ({len(errors)} issue{'s' if len(errors) != 1 else ''})")
        return 1
    print(f"plan_check: OK ({'new' if a.new else 'default'})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
