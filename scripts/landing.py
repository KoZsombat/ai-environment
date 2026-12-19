#!/usr/bin/env python3
"""Landing loop helpers: start an issue workspace and evaluate merge gates.

usage: landing.py [--root DIR] start <issue>
       landing.py [--root DIR] evaluate --checks FILE --evidence PATH --labels FILE
Green checks plus retained evidence land unless a one-way label is present.
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def fail(message):
    print("landing: %s" % message, file=sys.stderr)
    return 1


def start(root, issue):
    if not issue.isdigit():
        return fail("issue must be a number")
    root = Path(root).resolve()
    branch = "spec/issue-%s" % issue
    work = root / ".worktrees" / ("issue-%s" % issue)
    if work.exists():
        return fail("worktree already exists: %s" % work)
    work.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        ["git", "-C", str(root), "worktree", "add", str(work), "-b", branch],
        capture_output=True, text=True,
    )
    if proc.returncode != 0:
        return fail(proc.stderr.strip() or "git worktree add failed")
    gh = shutil.which("gh")
    if gh:
        subprocess.run(
            [gh, "issue", "edit", issue, "--add-label", "spec:task"],
            cwd=work, capture_output=True, text=True,
        )
    print("branch=%s" % branch)
    print("worktree=%s" % work)
    return 0


def evaluate(args):
    checks = Path(args.checks).read_text(encoding="utf-8").splitlines() if args.checks else []
    if not checks:
        return fail("hold: no required checks supplied")
    bad = [
        line.strip()
        for line in checks
        if line.strip() and not (
            line.strip().lower().endswith("=pass")
            or line.strip().lower().endswith(": pass")
            or line.strip().lower() == "pass"
        )
    ]
    if bad:
        return fail("hold: failing required checks: %s" % ", ".join(bad))
    evidence = Path(args.evidence) if args.evidence else None
    if not evidence or not evidence.is_file() or evidence.stat().st_size == 0:
        return fail("hold: no retained runtime evidence")
    labels = Path(args.labels).read_text(encoding="utf-8").splitlines() if args.labels else []
    labels = {label.strip().lower() for label in labels if label.strip()}
    if "one-way" in labels or "one-way:hold" in labels:
        return fail("hold: one-way issue needs human approval")
    if "release:skip" in labels:
        print("note: release:skip set")
    print("land: checks green, evidence retained, no one-way hold")
    return 0


def sample(args):
    merged = Path(args.merged).read_text(encoding="utf-8").splitlines() if args.merged else []
    merged = [line for line in merged if line.strip()]
    if not merged:
        return fail("no merged PRs to sample")
    step = int(args.every)
    picked = [item for index, item in enumerate(merged, 1) if index == 1 or index % step == 0]
    print("sampled %s of %s merged PRs" % (len(picked), len(merged)))
    for item in picked:
        print(item)
    return 0


def main():
    parser = argparse.ArgumentParser(description="Landing loop helpers.")
    parser.add_argument("--root", default=".")
    parser.add_argument("command", choices=["start", "evaluate", "sample"])
    parser.add_argument("value", nargs="?", default="")
    parser.add_argument("--checks", default="")
    parser.add_argument("--evidence", default="")
    parser.add_argument("--labels", default="")
    parser.add_argument("--merged", default="")
    parser.add_argument("--every", default="10")
    args = parser.parse_intermixed_args()
    if args.command == "start":
        return start(args.root, args.value)
    if args.command == "evaluate":
        return evaluate(args)
    return sample(args)


if __name__ == "__main__":
    sys.exit(main())
