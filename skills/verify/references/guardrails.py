#!/usr/bin/env python3
"""Deterministic stack-neutral guardrails for a repo.

usage: python3 guardrails.py [--root DIR] [--changed path,...] [--owned-map FILE]
                             [--pr-body FILE] [--detect DIR]
Checks the repo's own files and rules; never writes framework configs.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".worktrees", ".pytest_cache"}
SECRET = re.compile(
    r"(sk-[A-Za-z0-9]{16,}|API_KEY\s*=\s*\S+|TOKEN\s*=\s*\S+|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
)
SUPPRESSION = re.compile(
    r"(#\s*(noqa|type:\s*ignore)|//\s*eslint-disable|@ts-ignore|/\*\s*eslint-disable)"
)
TAUTOLOGY = re.compile(
    r"(\bassert\s+([A-Za-z_][\w.]*)\s*==\s*\2\b|"
    r"\bexpect\(\s*([A-Za-z_][\w.]*)\s*\)\.toBe\(\s*\3\s*\)|"
    r"\bassertEqual\(\s*([A-Za-z_][\w.]*)\s*,\s*\4\s*\))"
)
GUARDRAIL_PATH = re.compile(r"(^|/)(tests?/|scripts/check-|.*(guard|lint))")


def text_files(root):
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and d != "docs"]
        for name in files:
            path = Path(base) / name
            try:
                if path.stat().st_size > 512_000:
                    continue
                yield path, path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue


def check_feature_map(root, bad):
    path = root / "docs/feature-map.md"
    if not path.is_file():
        return
    lines = path.read_text(encoding="utf-8").splitlines()
    header = None
    for line in lines:
        if not line.lstrip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            header = cells
            continue
        if all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        row = dict(zip(header, cells))
        evidence = row.get("Evidence", "").strip()
        if not evidence or evidence in {"-", "none"}:
            bad.append("feature-map: missing evidence for row %s" % (row.get("Feature", "?")))


def run_checks(root, changed, owned_map, pr_body):
    bad = []
    boundaries = []
    bfile = root / "guardrails.boundaries"
    if bfile.is_file():
        for line in bfile.read_text(encoding="utf-8").splitlines():
            if "=>" in line and not line.strip().startswith("#"):
                prefix, pattern = line.split("=>", 1)
                boundaries.append((prefix.strip(), re.compile(pattern.strip())))
    bodies = {}
    for path, text in text_files(root):
        rel = path.relative_to(root).as_posix()
        bodies[rel] = text
        for i, line in enumerate(text.splitlines(), 1):
            if SECRET.search(line):
                bad.append("secret: %s:%s" % (rel, i))
            if SUPPRESSION.search(line) and "guardrails: allow" not in line:
                bad.append("suppression: %s:%s" % (rel, i))
            if TAUTOLOGY.search(line):
                bad.append("tautological-test: %s:%s" % (rel, i))
        for prefix, pattern in boundaries:
            if rel.startswith(prefix):
                for i, line in enumerate(text.splitlines(), 1):
                    if pattern.search(line):
                        bad.append("boundary-import: %s:%s (%s)" % (rel, i, prefix))
    check_feature_map(root, bad)
    if owned_map:
        owned = {
            line.strip()
            for line in Path(owned_map).read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")
        }
        for item in changed:
            if item and item not in owned:
                bad.append("owned-path-escape: %s" % item)
    if pr_body:
        body = Path(pr_body).read_text(encoding="utf-8").lower()
        if "fix-agent-mistake" in body:
            if not any(GUARDRAIL_PATH.search(p) for p in changed):
                bad.append("fix-agent-mistake: PR has no guardrail change")
    return bad


def detect(root):
    root = Path(root)
    checks = []
    if (root / "pyproject.toml").exists() or (root / "setup.py").exists():
        checks.append("python ruff/pytest")
    if (root / "package.json").exists():
        checks.append("js eslint")
    if (root / "go.mod").exists():
        checks.append("go go-vet")
    if (root / "Cargo.toml").exists():
        checks.append("rust clippy")
    return checks or ["unknown: name the repo's own tool and stop"]


def main():
    parser = argparse.ArgumentParser(description="Run deterministic guardrails.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--changed", default="")
    parser.add_argument("--owned-map", default="")
    parser.add_argument("--pr-body", default="")
    parser.add_argument("--detect", default="")
    args = parser.parse_args()
    if args.detect:
        print("\n".join(detect(args.detect)))
        return 0
    changed = [p.strip() for p in args.changed.split(",") if p.strip()]
    bad = run_checks(Path(args.root), changed, args.owned_map, args.pr_body)
    if bad:
        for line in sorted(set(bad)):
            print("FAIL %s" % line)
        return 1
    print("guardrails: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
