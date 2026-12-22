#!/usr/bin/env python3
"""Single-source-of-truth consistency checks for docs, counts and CLI flags.

Run from the repo root (or anywhere; paths resolve from this file):

    python3 product-ui/scripts/check_docs.py
    python3 product-ui/scripts/check_docs.py --root /tmp/mutated-copy   # test a copy

Exits 0 when consistent, 1 on drift. Each finding prints file:line and a check id.
Checks (keep this list and CHECKS in sync):
  reference-count    README reference badge matches product-ui/references/*.md
  script-inventory   README script tree matches product-ui/scripts/ (no __pycache__);
                     every scripts/<name> mentioned in docs exists, and every README
                     script name exists
  preview-count      README/AGENTS/website README/index preview counts match
                     website/build.py PREVIEWS (and the demo-card count in index.html)
  screenshot-count   website README screenshot counts match website/screenshots/*.png
                     and build.py SCREENSHOT_FOLDERS
  roadmap-name       No assigned doc points at the old todos.md filename; TODO.MD is linked
  cli-flags          Documented flags exist in the owning scripts; command chunks only
                     pair a script with flags that script defines
  stale-check-claims No doc claims check.mjs is local/file-only; --url stays documented
  retention          Docs mentioning Retention stance list none|habit|social|combined
                     and state default none; plan_check.py keeps the same allowed set
  measure            SKILL/build-guide/premium/styles/website keep the 80ch cap and
                     the check.mjs >85ch measurement tolerance
  celebration        details.md and mobile.md keep the celebration cap <=1.5s
  palette            palette.py keeps golden-angle default and same-hue tonal mode;
                     docs keep golden-angle + tonal same-hue +/-10 degree wording
  gate-scope         Product-only gate questions (stack/data/retention) apply to
                     product/app work; simple landings skip them
  verified-scope     README/SKILL/BUILD/AGENTS/website keep verified HTML/CSS/JS scope
                     and guidance-only wording for other stacks
  flow-mode          check.mjs has --flows; fixtures exist; README/AGENTS/SKILL/BUILD/
                     build-guide document the command, fixtures and caveats
  ci-workflow        .github/workflows/checks.yml runs check_docs.py, root STYLE.md
                     plan_check --new, and both check.mjs flow smoke commands
  return-moment      SKILL/surfaces/mobile/template name the natural return moment,
                     payoff and peak-end; plan_check.py enforces the three lines
  geometry-checks    check.mjs probes double lines, mixed/nested radius, sticky-under-
                     header and select arrows; design_lint catches select/double divider;
                     docs name the hard-fail checks
""" 
from __future__ import annotations

import argparse
import html
import importlib.util
import json
import re
import sys
from pathlib import Path

DEFAULT_ROOT = Path(__file__).resolve().parents[2]

DOC_PATHS = (
    "README.md",
    "AGENTS.md",
    "product-ui/SKILL.md",
    "product-ui/BUILD.md",
    "product-ui/references/build-guide.md",
    "product-ui/references/styles.md",
    "product-ui/references/premium.md",
    "product-ui/references/mobile.md",
    "product-ui/references/details.md",
    "product-ui/references/surfaces.md",
    "product-ui/references/extract-taste.md",
    "product-ui/references/style-variants.md",
    "product-ui/references/design-system-loop.md",
    "product-ui/references/feedback-loop.md",
    "product-ui/references/multi-page.md",
    "product-ui/references/components.md",
    "product-ui/references/devices.md",
    "product-ui/references/landing-references.md",
    "product-ui/references/ai-startups.md",
    "product-ui/references/production.md",
    "product-ui/references/brands.md",
    "website/README.md",
    "website/index.html",
    "docs/accessibility-audit.md",
    "docs/perf.md",
    "docs/design-eval.md",
)

REQUIRED_FLAGS = (
    "--url", "--states", "--flows", "--tonal", "--new", "--verify", "--taste",
    "--schema", "--report", "--baseline", "--wait-for", "--timeout",
)

FLAG_OWNERS = {
    "--url": ("check.mjs",),
    "--states": ("check.mjs",),
    "--flows": ("check.mjs",),
    "--wait-for": ("check.mjs",),
    "--timeout": ("check.mjs",),
    "--tonal": ("palette.py",),
    "--new": ("plan_check.py",),
    "--verify": ("scaffold.py",),
    "--taste": ("inspect_styles.py",),
    "--schema": ("scaffold.py", "style_variants.py", "design_system.py"),
    "--report": ("design_lint.py",),
    "--baseline": ("design_lint.py",),
}

CHECKS = (
    "reference-count", "script-inventory", "preview-count", "screenshot-count",
    "roadmap-name", "cli-flags", "stale-check-claims", "retention", "measure",
    "celebration", "palette", "gate-scope", "verified-scope", "flow-mode",
    "ci-workflow", "return-moment", "geometry-checks",
)

CHECK_DESCRIPTIONS = {
    "reference-count": "README reference badge matches product-ui/references/*.md",
    "script-inventory": "README script map and docs scripts/<name> paths match product-ui/scripts/",
    "preview-count": "README/AGENTS/website preview claims match website/build.py PREVIEWS and demo cards",
    "screenshot-count": "website README screenshot counts match website/screenshots and build.py folders",
    "roadmap-name": "assigned docs use TODO.MD, never old todos.md",
    "cli-flags": "documented flags exist in owning scripts; command chunks pair script + flag correctly",
    "stale-check-claims": "no doc claims check.mjs is local/file-only; --url stays documented",
    "retention": "Retention stance docs keep none|habit|social|combined + default none, matching plan_check.py",
    "measure": "SKILL/build-guide/premium/styles/website keep the 80ch cap and >85ch tolerance",
    "celebration": "details.md and mobile.md keep the celebration cap <=1.5s",
    "palette": "palette.py keeps golden-angle default + same-hue tonal; docs keep +/-10 degree wording",
    "gate-scope": "product-only gate questions apply to product/app work; simple landings skip them",
    "verified-scope": "README/SKILL/BUILD/AGENTS/website keep verified HTML/CSS/JS + guidance-only scope",
    "flow-mode": "check.mjs --flows + fixtures + docs commands, examples and caveats are present",
    "ci-workflow": "CI runs check_docs, root STYLE.md plan_check --new and both flow smoke commands",
    "return-moment": "docs name natural return moment, payoff and peak-end; plan_check enforces the three STYLE lines",
    "geometry-checks": "check.mjs/design_lint geometry probes exist and docs name the hard-fail checks",
}

NUMBER_WORDS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
    "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16, "seventeen": 17,
    "eighteen": 18, "nineteen": 19, "twenty": 20,
}

FLAG_RE = re.compile(r"(?<![\w-])--[a-z][a-z0-9-]*(?![\w-])")


class Ctx:
    def __init__(self, root: Path):
        self.root = root
        self.docs = {}
        for rel in DOC_PATHS:
            path = root / rel
            if path.is_file():
                self.docs[rel] = path.read_text(encoding="utf-8")
        self.findings = []
        self._build_mod = None

    def text(self, rel: str) -> str:
        return self.docs.get(rel, "")

    def add(self, rel: str, line: int, check: str, message: str) -> None:
        self.findings.append((rel, int(line), check, message))

    def build(self):
        if self._build_mod is None:
            path = self.root / "website" / "build.py"
            spec = importlib.util.spec_from_file_location("_check_docs_website_build", path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            self._build_mod = mod
        return self._build_mod


def line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def find_lines(text: str, pattern: str, flags: int = 0):
    for i, line in enumerate(text.splitlines(), 1):
        if re.search(pattern, line, flags):
            yield i, line


def has_flag(source: str, flag: str) -> bool:
    return re.search(r"(?<![\w-])" + re.escape(flag) + r"(?![\w-])", source) is not None


def parse_int(token: str):
    token = token.strip().lower()
    if token.isdigit():
        return int(token)
    return NUMBER_WORDS.get(token)


def expect_count(ctx: Ctx, rel: str, pattern: str, expected, label: str, flags: int = 0,
                 group: int = 1, second=None) -> None:
    text = ctx.text(rel)
    if not text:
        ctx.add(rel, 1, "", f"missing required doc file: {rel}")
        return
    matches = list(re.finditer(pattern, text, flags))
    if not matches:
        ctx.add(rel, 1, "", f"missing {label} claim (expected {expected})")
        return
    for m in matches:
        val = parse_int(m.group(group))
        if val is None:
            val = m.group(group)
        if val != expected:
            extra = ""
            if second is not None:
                val2 = parse_int(m.group(group + 1))
                if val2 != second:
                    extra = f" (also {m.group(group + 1)!r} vs actual {second})"
            ctx.add(rel, line_of(text, m.start()), "",
                    f"{label} says {m.group(group)!r}, actual {expected}{extra}")


def check_reference_count(ctx: Ctx, _counts):
    refs = sorted((ctx.root / "product-ui" / "references").glob("*.md"))
    count = len(refs)
    readme = ctx.text("README.md")
    if not readme:
        ctx.add("README.md", 1, "reference-count", "missing README.md")
        return
    for pat, label in (
        (r"reference%20files-(\d+)", "README reference badge"),
        (r'alt="(\d+) reference files"', "README reference alt text"),
    ):
        matches = list(re.finditer(pat, readme))
        if not matches:
            ctx.add("README.md", 1, "reference-count", f"missing {label}")
        for m in matches:
            if int(m.group(1)) != count:
                ctx.add("README.md", line_of(readme, m.start()), "reference-count",
                        f"{label} says {m.group(1)}, actual {count} reference files")
    _counts["references"] = count


def check_script_inventory(ctx: Ctx, counts):
    scripts_dir = ctx.root / "product-ui" / "scripts"
    actual = sorted(
        p.name for p in scripts_dir.iterdir()
        if p.is_file() and p.suffix in {".py", ".mjs"} and p.name != "__pycache__"
    )
    counts["scripts"] = len(actual)
    actual_set = set(actual)

    readme = ctx.text("README.md")
    tree_lines = list(find_lines(readme, r"^\s*scripts/\s+(.+)$"))
    if not tree_lines:
        ctx.add("README.md", 1, "script-inventory",
                "missing `scripts/` tree line in README repository map")
    else:
        line_no, line = tree_lines[0]
        listed = set(re.findall(r"[A-Za-z0-9_-]+\.(?:py|mjs)", line))
        missing = sorted(actual_set - listed)
        extra = sorted(listed - actual_set)
        if missing:
            ctx.add("README.md", line_no, "script-inventory",
                    f"README script map is missing: {', '.join(missing)}")
        if extra:
            ctx.add("README.md", line_no, "script-inventory",
                    f"README script map lists unknown scripts: {', '.join(extra)}")

    # Bare script names in README (allow the website build helper).
    allowed = actual_set | {"build.py"}
    for m in re.finditer(r"(?<![\w/.-])([a-z][a-z0-9_]*\.(?:py|mjs))(?![\w.-])", readme):
        if m.group(1) not in allowed:
            ctx.add("README.md", line_of(readme, m.start()), "script-inventory",
                    f"README mentions unknown script: {m.group(1)}")

    # Every scripts/<name> or product-ui/scripts/<name> path in assigned docs must exist.
    for rel, text in ctx.docs.items():
        for m in re.finditer(r"(?:product-ui/)?scripts/([A-Za-z0-9_.-]+\.(?:py|mjs))", text):
            if m.group(1) not in actual_set:
                ctx.add(rel, line_of(text, m.start()), "script-inventory",
                        f"doc references unknown script: {m.group(0)}")


def check_preview_count(ctx: Ctx, counts):
    try:
        mod = ctx.build()
        previews = mod.PREVIEWS
    except Exception as exc:  # pragma: no cover - defensive report
        ctx.add("website/build.py", 1, "preview-count", f"could not load PREVIEWS: {exc}")
        return
    pcount = len(previews)
    counts["previews"] = pcount
    for name, src in previews.items():
        if not (ctx.root / src).is_file():
            ctx.add("website/build.py", 1, "preview-count",
                    f"PREVIEWS entry {name} points at missing {src}")
    exemplar_previews = sum(1 for src in previews.values() if "assets/exemplars/" in src)
    exemplars_dir = ctx.root / "product-ui" / "assets" / "exemplars"
    style_exemplars = len(list(exemplars_dir.glob("style-*.html")))

    claims = [
        ("README.md", r"All\s+(\d+)\s+previews", pcount, "README preview count", re.I),
        ("README.md", r"\((\d+)\s+exemplars:", exemplar_previews, "README exemplar preview count", 0),
        ("README.md", r"(\d+)\s+calibrated\s+finishes", style_exemplars, "README calibrated finish count", re.I),
        ("AGENTS.md", r"all\s+(\d+)\s+previews", pcount, "AGENTS preview count", re.I),
        ("AGENTS.md", r"([A-Za-z]+)\s+finish-calibration\s+pages", style_exemplars, "AGENTS finish exemplar count", re.I),
        ("website/README.md", r"copies\s+all\s+(\d+)\s+previews", pcount, "website README preview count", re.I),
        ("website/index.html", r"(\d+)\s+preview\s+pages", pcount, "website index preview-page count", re.I),
        ("website/index.html", r"([A-Za-z]+)\s+previews,", pcount, "website index preview-count heading", 0),
    ]
    for rel, pattern, expected, label, flags in claims:
        expect_count(ctx, rel, pattern, expected, label, flags)

    index = ctx.text("website/index.html")
    cards = len(re.findall(r'class="demo-card"', index))
    if cards != pcount:
        ctx.add("website/index.html", 1, "preview-count",
                f"demo-card count is {cards}, build.py PREVIEWS has {pcount}")


def check_screenshot_count(ctx: Ctx, counts):
    shots = sorted((ctx.root / "website" / "screenshots").rglob("*.png"))
    total = len(shots)
    desktop = sum(1 for p in shots if p.name.startswith("desktop-"))
    mobile = sum(1 for p in shots if p.name.startswith("mobile-"))
    counts["screenshots"] = total

    readme = ctx.text("website/README.md")
    if not readme:
        ctx.add("website/README.md", 1, "screenshot-count", "missing website/README.md")
    else:
        m = re.search(r"copies\s+the\s+(\d+)\s+screenshots", readme, re.I)
        if not m:
            ctx.add("website/README.md", 1, "screenshot-count",
                    f"missing screenshot count claim (expected {total})")
        elif int(m.group(1)) != total:
            ctx.add("website/README.md", line_of(readme, m.start()), "screenshot-count",
                    f"website README says {m.group(1)} screenshots, actual {total}")
        m = re.search(r"\((\d+)\s+desktop,\s+(\d+)\s+phone\)", readme, re.I)
        if not m:
            ctx.add("website/README.md", 1, "screenshot-count",
                    f"missing desktop/phone split claim (expected {desktop} desktop, {mobile} phone)")
        elif int(m.group(1)) != desktop or int(m.group(2)) != mobile:
            ctx.add("website/README.md", line_of(readme, m.start()), "screenshot-count",
                    f"website README says {m.group(1)} desktop / {m.group(2)} phone screenshots, "
                    f"actual {desktop} desktop / {mobile} mobile")

    try:
        mod = ctx.build()
        folders = list(mod.SCREENSHOT_FOLDERS)
    except Exception as exc:  # pragma: no cover
        ctx.add("website/build.py", 1, "screenshot-count",
                f"could not load SCREENSHOT_FOLDERS: {exc}")
        return
    for folder in folders:
        folder_dir = ctx.root / "website" / "screenshots" / folder
        if not list(folder_dir.glob("desktop-*.png")):
            ctx.add("website/build.py", 1, "screenshot-count",
                    f"SCREENSHOT_FOLDERS entry {folder} has no desktop-*.png")
    for shot in shots:
        if shot.parent.name not in folders:
            ctx.add(str(shot.relative_to(ctx.root)), 1, "screenshot-count",
                    f"screenshot folder {shot.parent.name!r} is not in build.py SCREENSHOT_FOLDERS")


def check_roadmap_name(ctx: Ctx, _counts):
    for rel, text in ctx.docs.items():
        for m in re.finditer(r"\btodos\.md\b", text):
            ctx.add(rel, line_of(text, m.start()), "roadmap-name",
                    "references old todos.md filename; use TODO.MD")
    for rel in ("README.md", "AGENTS.md", "website/index.html", "docs/design-eval.md"):
        if "TODO.MD" not in ctx.text(rel):
            ctx.add(rel, 1, "roadmap-name", "missing TODO.MD roadmap reference")


def _code_chunks(text: str):
    """Yield (line_no, chunk) for inline backtick spans and fenced code lines."""
    in_fence = False
    for i, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            yield i, line
        else:
            for m in re.finditer(r"`([^`\n]+)`", line):
                yield i, m.group(1)


def check_cli_flags(ctx: Ctx, _counts):
    scripts_dir = ctx.root / "product-ui" / "scripts"
    sources = {}
    for script in {s for owners in FLAG_OWNERS.values() for s in owners}:
        path = scripts_dir / script
        if not path.is_file():
            ctx.add(f"product-ui/scripts/{script}", 1, "cli-flags", "owner script is missing")
            continue
        sources[script] = path.read_text(encoding="utf-8")

    for flag, owners in FLAG_OWNERS.items():
        for script in owners:
            if script in sources and not has_flag(sources[script], flag):
                ctx.add(f"product-ui/scripts/{script}", 1, "cli-flags",
                        f"script no longer defines documented flag {flag}")
        mentioned = sum(
            1 for text in ctx.docs.values()
            if re.search(r"(?<![\w-])" + re.escape(flag) + r"(?![\w-])", text)
        )
        if mentioned == 0:
            ctx.add("README.md", 1, "cli-flags",
                    f"required script flag {flag} is not documented anywhere")

    # Command chunks: a script paired with flags it does not define is stale.
    for rel, text in ctx.docs.items():
        for line_no, chunk in _code_chunks(text):
            script_names = re.findall(r"(?<![\w.-])([A-Za-z0-9_-]+\.(?:py|mjs))(?![\w.-])", chunk)
            if not script_names:
                continue
            known = [s for s in script_names if s in sources]
            if not known:
                continue
            flags = set(FLAG_RE.findall(chunk))
            for flag in sorted(flags):
                if flag not in FLAG_OWNERS:
                    continue
                if not any(has_flag(sources[s], flag) for s in known):
                    ctx.add(rel, line_no, "cli-flags",
                            f"command mentions {flag} with {', '.join(known)}, but "
                            f"it belongs to {', '.join(FLAG_OWNERS[flag])}")


def check_stale_check_claims(ctx: Ctx, _counts):
    stale = re.compile(
        r"check\.mjs[^\n]{0,140}(?:local[- ]?only|file[- ]?only|local[- ]?html[- ]?only|"
        r"only\s+(?:checks?|works?|supports?)\s+(?:local|file)|local\s+(?:files?|html)\s+only|"
        r"only\s+local\s+(?:files?|html))", re.I)
    for rel, text in ctx.docs.items():
        for i, line in enumerate(text.splitlines(), 1):
            if stale.search(line):
                ctx.add(rel, i, "stale-check-claims",
                        "stale claim that check.mjs is local/file-only (it supports --url too)")
    for rel in ("README.md", "AGENTS.md", "product-ui/SKILL.md", "product-ui/BUILD.md",
                "product-ui/references/build-guide.md", "website/index.html"):
        if not re.search(r"(?<![\w-])--url(?![\w-])", ctx.text(rel)):
            ctx.add(rel, 1, "stale-check-claims", "missing --url coverage for check.mjs")


def check_retention(ctx: Ctx, _counts):
    plan = ctx.root / "product-ui" / "scripts" / "plan_check.py"
    if plan.is_file():
        src = plan.read_text(encoding="utf-8")
        m = re.search(r"RETENTION\s*=\s*\(([^)]*)\)", src)
        vals = set(re.findall(r"['\"]([a-z]+)['\"]", m.group(1))) if m else set()
        if vals != {"none", "habit", "social", "combined"}:
            ctx.add("product-ui/scripts/plan_check.py", 1, "retention",
                    f"RETENTION set is {sorted(vals)}, expected none|habit|social|combined")
    else:
        ctx.add("product-ui/scripts/plan_check.py", 1, "retention", "plan_check.py is missing")

    for rel, text in ctx.docs.items():
        if not re.search(r"retention\s+stance", text, re.I):
            continue
        for value in ("none", "habit", "social", "combined"):
            if not re.search(r"\b" + value + r"\b", text):
                ctx.add(rel, 1, "retention",
                        f"mentions Retention stance but omits '{value}' from none|habit|social|combined")
        if not re.search(r"(?:default[^.\n]{0,80}\bnone\b|\bnone\b[^.\n]{0,80}\bdefault\b)", text, re.I):
            ctx.add(rel, 1, "retention",
                    "mentions Retention stance but does not state default none")


def check_measure(ctx: Ctx, _counts):
    docs = ("product-ui/SKILL.md", "product-ui/references/build-guide.md",
            "product-ui/references/premium.md", "product-ui/references/styles.md",
            "website/index.html")
    for rel in docs:
        text = html.unescape(ctx.text(rel)) if rel.endswith(".html") else ctx.text(rel)
        if not text:
            ctx.add(rel, 1, "measure", "missing required doc file")
            continue
        if not re.search(r"(?:hard\s+cap|cap)\s*(?:of\s*)?80\b|\b80\s*ch\b", text, re.I):
            ctx.add(rel, 1, "measure", "missing 80ch measure hard cap")
        if not re.search(r">\s*85\s*ch", text, re.I):
            ctx.add(rel, 1, "measure", "missing check.mjs >85ch measurement tolerance")


def check_return_moment(ctx: Ctx, _counts):
    plan = ctx.root / "product-ui" / "scripts" / "plan_check.py"
    if plan.is_file():
        src = plan.read_text(encoding="utf-8")
        for label in ("Natural return moment", "Payoff moment", "Peak-end"):
            if label.lower() not in src.lower():
                ctx.add("product-ui/scripts/plan_check.py", 1, "return-moment",
                        f"plan_check.py is missing enforcement for {label}")
    else:
        ctx.add("product-ui/scripts/plan_check.py", 1, "return-moment", "plan_check.py is missing")
    for rel in ("product-ui/SKILL.md", "product-ui/references/surfaces.md",
                "product-ui/references/mobile.md"):
        text = ctx.text(rel)
        if not text:
            ctx.add(rel, 1, "return-moment", "missing required doc file")
            continue
        if not re.search(r"natural\s+return\s+moment", text, re.I):
            ctx.add(rel, 1, "return-moment", "missing natural return moment rule")
        if not re.search(r"payoff\s+moment|peak-end", text, re.I):
            ctx.add(rel, 1, "return-moment", "missing payoff/peak-end rule")
    fixture = ctx.root / ".github" / "fixtures" / "style-new.md"
    if fixture.is_file():
        ftext = fixture.read_text(encoding="utf-8")
        for label in ("Natural return moment", "Payoff moment", "Peak-end ending"):
            if label.lower() not in ftext.lower():
                ctx.add(".github/fixtures/style-new.md", 1, "return-moment",
                        f"CI style fixture missing {label}")
    tmpl_path = ctx.root / "product-ui" / "assets" / "STYLE.template.md"
    if not tmpl_path.is_file():
        ctx.add("product-ui/assets/STYLE.template.md", 1, "return-moment", "missing required doc file")
    else:
        tmpl = tmpl_path.read_text(encoding="utf-8")
        for label in ("Natural return moment", "Payoff moment", "Peak-end"):
            if label.lower() not in tmpl.lower():
                ctx.add("product-ui/assets/STYLE.template.md", 1, "return-moment",
                        f"STYLE template missing {label} line")


def check_geometry_checks(ctx: Ctx, _counts):
    check_mjs = ctx.root / "product-ui" / "scripts" / "check.mjs"
    if check_mjs.is_file():
        src = check_mjs.read_text(encoding="utf-8")
        for token in ("doubleLine", "mixedRadius", "nestedRadius", "stickyUnderHeader", "appHome", "selectArrow", "tightSelect"):
            if token not in src:
                ctx.add("product-ui/scripts/check.mjs", 1, "geometry-checks",
                        f"check.mjs is missing geometry probe {token}")
    else:
        ctx.add("product-ui/scripts/check.mjs", 1, "geometry-checks", "check.mjs is missing")
    lint = ctx.root / "product-ui" / "scripts" / "design_lint.py"
    if lint.is_file():
        src = lint.read_text(encoding="utf-8")
        for rule in ("quality/select-arrow", "quality/double-divider"):
            if rule not in src:
                ctx.add("product-ui/scripts/design_lint.py", 1, "geometry-checks",
                        f"design_lint.py is missing rule {rule}")
    else:
        ctx.add("product-ui/scripts/design_lint.py", 1, "geometry-checks", "design_lint.py is missing")
    for rel, needles in (
        ("product-ui/SKILL.md", ("mixed surface radius", "nested radius mismatch", "double divider lines", "sticky element parks under header", "select arrow geometry", "app home not a showcase")),
        ("product-ui/references/details.md", ("mixed surface radius", "nested radius mismatch", "double divider lines", "sticky element parks under header", "app home not a showcase")),
    ):
        text = ctx.text(rel)
        for needle in needles:
            if needle not in text:
                ctx.add(rel, 1, "geometry-checks", f"missing hard-fail rule reference: {needle}")


def check_celebration(ctx: Ctx, _counts):
    for rel in ("product-ui/references/details.md", "product-ui/references/mobile.md"):
        text = ctx.text(rel)
        if not re.search(r"celebration", text, re.I):
            ctx.add(rel, 1, "celebration", "missing celebration rule")
        if not re.search(r"1\.5\s*s", text, re.I):
            ctx.add(rel, 1, "celebration", "missing celebration cap <=1.5s")


def check_palette(ctx: Ctx, _counts):
    src_path = ctx.root / "product-ui" / "scripts" / "palette.py"
    if not src_path.is_file():
        ctx.add("product-ui/scripts/palette.py", 1, "palette", "palette.py is missing")
    else:
        src = src_path.read_text(encoding="utf-8")
        if not re.search(r"GOLDEN_ANGLE\s*=\s*137\.5", src):
            ctx.add("product-ui/scripts/palette.py", 1, "palette",
                    "golden-angle constant is not 137.5")
        if not has_flag(src, "--tonal"):
            ctx.add("product-ui/scripts/palette.py", 1, "palette", "missing --tonal flag")
        if not re.search(r"if\s+tonal\s*:[^\n]*\n(?:\s*#.*\n)*\s*AH\s*=\s*H\b", src):
            ctx.add("product-ui/scripts/palette.py", 1, "palette",
                    "tonal mode no longer keeps the main hue (AH = H)")
    docs = ("product-ui/SKILL.md", "AGENTS.md", "product-ui/references/premium.md",
            "product-ui/references/styles.md", "website/index.html")
    for rel in docs:
        text = html.unescape(ctx.text(rel)) if rel.endswith(".html") else ctx.text(rel)
        if not re.search(r"golden[- ]angle", text, re.I):
            ctx.add(rel, 1, "palette", "missing golden-angle default wording")
        if not re.search(r"(?:\u00b1\s*10|\+/- ?10|same[- ]hue[^\n]{0,60}10\s)", text, re.I):
            ctx.add(rel, 1, "palette", "missing tonal same-hue +/-10 degree wording")


def check_gate_scope(ctx: Ctx, _counts):
    docs = ("product-ui/SKILL.md", "product-ui/BUILD.md", "README.md",
            "AGENTS.md", "product-ui/references/build-guide.md")
    for rel in docs:
        text = ctx.text(rel)
        found = False
        for line in text.splitlines():
            if not re.search(r"simple landing", line, re.I):
                continue
            if re.search(r"\b(?:skip|skips|only|product/app)\b", line, re.I):
                found = True
                break
        if not found:
            ctx.add(rel, 1, "gate-scope",
                    "missing rule that stack/data/retention gate questions are for "
                    "product/app work only and simple landings skip them")


def check_verified_scope(ctx: Ctx, _counts):
    docs = ("README.md", "product-ui/SKILL.md", "product-ui/BUILD.md",
            "AGENTS.md", "website/README.md", "website/index.html")
    html_marker = re.compile(
        r"single-file\s+HTML|HTML\s*/\s*CSS\s*/\s*JS|HTML,\s*CSS\s+and\s+JavaScript", re.I)
    for rel in docs:
        text = html.unescape(ctx.text(rel)) if rel.endswith(".html") else ctx.text(rel)
        if not html_marker.search(text):
            ctx.add(rel, 1, "verified-scope",
                    "missing verified single-file HTML/CSS/JS scope statement")
        if not re.search(r"guidance[- ]only", text, re.I):
            ctx.add(rel, 1, "verified-scope",
                    "missing guidance-only wording for non-HTML stacks")


def check_flow_mode(ctx: Ctx, _counts):
    fixtures = ctx.root / "product-ui" / "fixtures" / "flows"
    for name in ("lexi.json", "form-dialog.json"):
        path = fixtures / name
        if not path.is_file():
            ctx.add(str(path.relative_to(ctx.root)), 1, "flow-mode", "missing flow fixture")
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(data.get("steps"), list) or not data["steps"]:
                ctx.add(str(path.relative_to(ctx.root)), 1, "flow-mode",
                        "flow fixture has no non-empty steps list")
        except Exception as exc:
            ctx.add(str(path.relative_to(ctx.root)), 1, "flow-mode", f"invalid JSON: {exc}")
    if not (fixtures / "form-dialog.html").is_file():
        ctx.add("product-ui/fixtures/flows/form-dialog.html", 1, "flow-mode",
                "missing flow fixture page")

    check_mjs = ctx.root / "product-ui" / "scripts" / "check.mjs"
    if check_mjs.is_file() and not has_flag(check_mjs.read_text(encoding="utf-8"), "--flows"):
        ctx.add("product-ui/scripts/check.mjs", 1, "flow-mode", "missing --flows flag")

    docs = ("README.md", "AGENTS.md", "product-ui/SKILL.md", "product-ui/BUILD.md",
            "product-ui/references/build-guide.md")
    for rel in docs:
        text = ctx.text(rel)
        if not has_flag(text, "--flows"):
            ctx.add(rel, 1, "flow-mode", "missing --flows documentation")
        if "fixtures/flows/lexi.json" not in text:
            ctx.add(rel, 1, "flow-mode", "missing lexi flow fixture example")
    for rel in ("README.md", "AGENTS.md", "product-ui/references/build-guide.md"):
        if "form-dialog" not in ctx.text(rel):
            ctx.add(rel, 1, "flow-mode", "missing form-dialog flow fixture mention")

    guide = ctx.text("product-ui/references/build-guide.md").lower()
    for token in ("shadow dom", "hover", "mousemoved", "drag", "upload", "iframe",
                  "native", "visible", "hit-test", "disabled", "console"):
        if token not in guide:
            ctx.add("product-ui/references/build-guide.md", 1, "flow-mode",
                    f"flow caveats missing '{token}'")


def check_ci_workflow(ctx: Ctx, _counts):
    rel = ".github/workflows/checks.yml"
    path = ctx.root / rel
    if not path.is_file():
        ctx.add(rel, 1, "ci-workflow", "workflow file is missing")
        return
    text = path.read_text(encoding="utf-8")
    required = (
        "python3 product-ui/scripts/check_docs.py",
        "python3 product-ui/scripts/plan_check.py STYLE.md --new",
        "bun product-ui/scripts/check.mjs pages/lexi.html --scheme light --states --flows product-ui/fixtures/flows/lexi.json",
        "bun product-ui/scripts/check.mjs product-ui/fixtures/flows/form-dialog.html --scheme light --flows product-ui/fixtures/flows/form-dialog.json",
    )
    for needle in required:
        if needle not in text:
            ctx.add(rel, 1, "ci-workflow", f"missing CI command: {needle}")


RUNNERS = {
    "reference-count": check_reference_count,
    "script-inventory": check_script_inventory,
    "preview-count": check_preview_count,
    "screenshot-count": check_screenshot_count,
    "roadmap-name": check_roadmap_name,
    "cli-flags": check_cli_flags,
    "stale-check-claims": check_stale_check_claims,
    "retention": check_retention,
    "measure": check_measure,
    "celebration": check_celebration,
    "return-moment": check_return_moment,
    "geometry-checks": check_geometry_checks,
    "palette": check_palette,
    "gate-scope": check_gate_scope,
    "verified-scope": check_verified_scope,
    "flow-mode": check_flow_mode,
    "ci-workflow": check_ci_workflow,
}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Check docs counts, flags, filenames and core rule invariants for drift.",
        epilog="Checks:\n" + "\n".join(
            f"  {cid:<18} {CHECK_DESCRIPTIONS[cid]}" for cid in CHECKS
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--root", default=str(DEFAULT_ROOT),
                        help="Repo root to check (default: this checkout; useful for mutation tests)")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    ctx = Ctx(root)
    counts = {}
    for check_id in CHECKS:
        ctx.findings_before = len(ctx.findings)
        RUNNERS[check_id](ctx, counts)
        # Fill in the check id for findings emitted by shared helpers.
        for idx in range(ctx.findings_before, len(ctx.findings)):
            rel, line, cid, msg = ctx.findings[idx]
            if not cid:
                ctx.findings[idx] = (rel, line, check_id, msg)

    label = f" ({root})" if root != DEFAULT_ROOT else ""
    if ctx.findings:
        print(f"check_docs: FAIL — {len(ctx.findings)} drift finding(s){label}", file=sys.stderr)
        for rel, line, check_id, msg in ctx.findings:
            print(f"{rel}:{line}: [{check_id}] {msg}", file=sys.stderr)
        return 1
    summary = ", ".join(
        f"{counts[k]} {k}" for k in ("references", "scripts", "previews", "screenshots") if k in counts
    )
    print(f"check_docs: OK — {len(CHECKS)} checks passed{label} ({summary})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
