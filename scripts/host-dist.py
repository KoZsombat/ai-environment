#!/usr/bin/env python3
"""Host manifests, slash-command wrappers and invocation metadata checks.

usage: host-dist.py check
       host-dist.py build --host omp|claude-code --out DIR
       host-dist.py metadata
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOSTS = ["omp", "claude-code"]


def skills():
    return sorted(
        p.name for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").is_file()
    )


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def check():
    names = skills()
    errors = []
    inv = load("extras/invocation.json")
    for key in ("user_invoked", "model_invoked", "explicit_only", "auto_confirmed"):
        if key not in inv:
            errors.append("invocation metadata missing %s" % key)
    for host in HOSTS:
        manifest = load("extras/%s/plugin.json" % host)
        for key in ("name", "version", "host", "skills", "commands", "hooks", "session_start"):
            if key not in manifest:
                errors.append("%s manifest missing %s" % (host, key))
        if manifest.get("host") != host:
            errors.append("%s manifest host mismatch" % host)
        for skill in names:
            if not (ROOT / "skills" / skill / "SKILL.md").is_file():
                errors.append("missing skill file %s" % skill)
        if not (ROOT / manifest.get("hooks", "")).is_file():
            errors.append("%s hook path missing" % host)
        if not (ROOT / manifest.get("session_start", "")).is_file():
            errors.append("%s session start missing" % host)
    if len(set(names)) != len(names) or not names:
        errors.append("skill list is empty or duplicated")
    return names, errors


def build(host, out):
    names, errors = check()
    if host not in HOSTS:
        print("FAIL unknown host %s" % host, file=sys.stderr)
        return 2
    if errors:
        for error in errors:
            print("FAIL %s" % error)
        return 1
    out = Path(out)
    commands = out / "commands"
    commands.mkdir(parents=True, exist_ok=True)
    for name in names:
        (commands / ("%s.md" % name)).write_text(
            "---\nname: %s\n---\n\n# /%s\n\nRead the installed `%s` skill and follow it.\n"
            % (name, name, name),
            encoding="utf-8",
        )
    (out / "manifest.json").write_text(
        json.dumps({"host": host, "skills": names, "commands": [n for n in names]}, indent=2) + "\n",
        encoding="utf-8",
    )
    print("built %s host package: %s skills, %s commands" % (host, len(names), len(names)))
    return 0


def metadata():
    names, errors = check()
    if errors:
        for error in errors:
            print("FAIL %s" % error)
        return 1
    inv = load("extras/invocation.json")
    for name in names:
        mode = "explicit-only" if name in inv["explicit_only"] else (
            "model-after-confirm" if name in inv["auto_confirmed"] else "user-and-model"
        )
        print("%s=%s" % (name, mode))
    return 0


def main():
    parser = argparse.ArgumentParser(description="Host distribution metadata.")
    parser.add_argument("command", choices=["check", "build", "metadata"])
    parser.add_argument("--host", default="omp")
    parser.add_argument("--out", default="")
    args = parser.parse_args()
    if args.command == "check":
        _, errors = check()
        if errors:
            for error in errors:
                print("FAIL %s" % error)
            return 1
        print("host manifests: ok (%s skills)" % len(skills()))
        return 0
    if args.command == "build":
        if not args.out:
            print("build needs --out DIR", file=sys.stderr)
            return 2
        return build(args.host, args.out)
    return metadata()


if __name__ == "__main__":
    sys.exit(main())
