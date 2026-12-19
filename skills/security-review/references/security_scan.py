#!/usr/bin/env python3
"""Small deterministic security scanner for fixtures and repos.

usage: security_scan.py <root>
Reports secrets, SQL concatenation, shell=True calls and raw HTML sinks.
"""
import os
import re
import sys
from pathlib import Path

SKIP = {".git", "node_modules", "__pycache__", ".worktrees", "docs"}
RULES = [
    ("secret", re.compile(r"(sk-[A-Za-z0-9]{16,}|API_KEY\s*=\s*[\"'][^\"']+|PRIVATE KEY-----)")),
    ("sql-concatenation", re.compile(r"(execute|query)\s*\(\s*[\"'][^\"']*[\"']\s*\+")),
    ("shell-injection", re.compile(r"(shell\s*=\s*True|os\.system\s*\(\s*[^\"']|eval\s*\(|exec\s*\()")),
    ("raw-html-sink", re.compile(r"(dangerouslySetInnerHTML|document\.write\s*\()")),
]


def scan(root):
    findings = []
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP]
        for name in files:
            path = Path(base) / name
            try:
                if path.stat().st_size > 512_000:
                    continue
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            rel = path.relative_to(root).as_posix()
            for number, line in enumerate(text.splitlines(), 1):
                for rule, pattern in RULES:
                    if pattern.search(line):
                        findings.append("%s:%s: %s" % (rel, number, rule))
    return findings


def main():
    if len(sys.argv) != 2:
        print("usage: security_scan.py <root>", file=sys.stderr)
        return 2
    root = Path(sys.argv[1])
    findings = scan(root)
    if findings:
        for item in findings:
            print("FAIL %s" % item)
        return 1
    print("security: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
