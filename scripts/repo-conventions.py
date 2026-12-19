#!/usr/bin/env python3
"""Infer a repo's commit/changelog conventions from its own history.

usage: repo-conventions.py infer [--root DIR]
       repo-conventions.py check --root DIR <message-file>
       repo-conventions.py install-hook --root DIR
Never imposes a convention on a repo with mixed or missing history.
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

CONVENTIONAL = re.compile(r"^([a-z]+)(\([A-Za-z0-9._/-]+\))?!?: \S")
TICKET = re.compile(r"^([A-Z][A-Z0-9]+-[0-9]+): \S")


def git(root, *args):
    proc = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True
    )
    return proc.returncode, proc.stdout


def commits(root):
    code, out = git(root, "log", "-n", "40", "--no-merges", "--pretty=format:%s%x00%b%x01")
    if code != 0:
        return []
    rows = []
    for chunk in out.split("\x01"):
        chunk = chunk.strip("\n")
        if not chunk:
            continue
        parts = chunk.split("\x00", 1)
        subject = parts[0].strip()
        body = parts[1] if len(parts) > 1 else ""
        if subject:
            rows.append((subject, body))
    return rows


def infer(root):
    root = Path(root)
    rows = commits(root)
    kinds = {"conventional": 0, "ticket": 0, "plain": 0}
    types = set()
    scopes = set()
    footers = set()
    for subject, body in rows:
        match = CONVENTIONAL.match(subject)
        if match:
            kinds["conventional"] += 1
            types.add(match.group(1))
            if match.group(2):
                scopes.add(match.group(2).strip("()"))
            continue
        match = TICKET.match(subject)
        if match:
            kinds["ticket"] += 1
            continue
        kinds["plain"] += 1
        for line in body.splitlines():
            match = re.match(r"^([A-Za-z-]+):\s+\S", line)
            if match:
                footers.add(match.group(1))
    total = len(rows)
    dominant = "none"
    if total >= 3:
        best, count = max(kinds.items(), key=lambda item: item[1])
        if count / total >= 0.7:
            dominant = best
    sections = []
    changelog = root / "CHANGELOG.md"
    if changelog.is_file():
        for line in changelog.read_text(encoding="utf-8").splitlines():
            match = re.match(r"^###\s+(.+?)\s*$", line)
            if match and match.group(1) not in sections:
                sections.append(match.group(1))
    return {
        "convention": dominant,
        "format": dominant,
        "types": ",".join(sorted(types)),
        "scopes": ",".join(sorted(scopes)),
        "footers": ",".join(sorted(footers)),
        "changelog_sections": ",".join(sections),
    }


def check_message(message, info):
    subject = message.splitlines()[0] if message.strip() else ""
    if not subject:
        return "empty commit message"
    if info["convention"] == "conventional":
        match = CONVENTIONAL.match(subject)
        if not match:
            return "subject must match <type>(<scope>)?: <imperative summary>"
        if info["types"] and match.group(1) not in info["types"].split(","):
            return "type %s is not in this repo's history (%s)" % (
                match.group(1),
                info["types"],
            )
    elif info["convention"] == "ticket":
        if not TICKET.match(subject):
            return "subject must start with this repo's ticket prefix (<KEY>-<n>: summary)"
    elif info["convention"] == "plain":
        if CONVENTIONAL.match(subject) or TICKET.match(subject):
            return "subject must be plain imperative without a type or ticket prefix"
    return ""


def install_hook(root):
    root = Path(root).resolve()
    info = infer(root)
    if info["convention"] == "none":
        print("no dominant convention: commit-msg hook not installed")
        return 0
    hooks = root / ".git/hooks"
    hooks.mkdir(parents=True, exist_ok=True)
    hook = hooks / "commit-msg"
    script = Path(__file__).resolve()
    hook.write_text(
        "#!/bin/sh\n"
        "set -eu\n"
        "python3 '%s' check --root \"$(git rev-parse --show-toplevel)\" \"$1\"\n"
        % script,
        encoding="utf-8",
    )
    os.chmod(hook, 0o755)
    print("installed commit-msg hook for %s convention" % info["convention"])
    return 0


def main():
    parser = argparse.ArgumentParser(description="Infer repo conventions from history.")
    parser.add_argument("command", choices=["infer", "check", "install-hook"])
    parser.add_argument("message", nargs="?", default="")
    parser.add_argument("--root", default=".")
    args = parser.parse_intermixed_args()
    if args.command == "infer":
        info = infer(args.root)
        for key in ("convention", "format", "types", "scopes", "footers", "changelog_sections"):
            print("%s=%s" % (key, info[key]))
        return 0
    if args.command == "install-hook":
        return install_hook(args.root)
    if not args.message:
        print("check needs a message file", file=sys.stderr)
        return 2
    message = Path(args.message).read_text(encoding="utf-8")
    info = infer(args.root)
    if info["convention"] == "none":
        print("no dominant convention: commit message not checked")
        return 0
    problem = check_message(message, info)
    if problem:
        print("convention: %s" % problem, file=sys.stderr)
        return 1
    print("convention: ok (%s)" % info["convention"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
