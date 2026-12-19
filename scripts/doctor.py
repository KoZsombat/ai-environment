#!/usr/bin/env python3
"""Existing-repo doctor and refactor wave helpers.

usage: doctor.py --root DIR [--require-green]
       doctor.py --root DIR --oracle FILE[,FILE]
       doctor.py --root DIR --verify-oracle FILE
       doctor.py --root DIR --owned PATHS --changed PATHS
Never writes framework configs or alters existing oracle tests.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path


def detect(root):
    root = Path(root)
    if (root / "pyproject.toml").exists() or (root / "setup.py").exists():
        return "python"
    if (root / "package.json").exists():
        return "js"
    if (root / "go.mod").exists():
        return "go"
    if (root / "Cargo.toml").exists():
        return "rust"
    return "shell"


def baseline(root):
    root = Path(root)
    verify = root / "verify.sh"
    if not verify.is_file():
        return "missing", "no verify.sh in repo"
    proc = subprocess.run(["sh", str(verify)], cwd=root, capture_output=True, text=True)
    if proc.returncode != 0:
        return "red", (proc.stderr or proc.stdout).strip()[-200:]
    return "green", "verify.sh passed"


def hash_files(root, files):
    root = Path(root)
    result = {}
    for item in files:
        path = root / item.strip()
        if not path.is_file():
            raise SystemExit("doctor: missing oracle file: %s" % item)
        result[item.strip()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser(description="Existing-repo doctor and refactor helpers.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--oracle", default="")
    parser.add_argument("--verify-oracle", default="")
    parser.add_argument("--owned", default="")
    parser.add_argument("--changed", default="")
    parser.add_argument("--require-green", action="store_true")
    args = parser.parse_args()
    root = Path(args.root)
    files = [p.strip() for p in args.oracle.split(",") if p.strip()]
    if files:
        print(json.dumps(hash_files(root, files), sort_keys=True))
        return 0
    if args.verify_oracle:
        oracle_file = Path(args.verify_oracle if Path(args.verify_oracle).is_absolute() else root / args.verify_oracle)
        try:
            expected = json.loads(oracle_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            print("doctor: oracle baseline missing or invalid", file=sys.stderr)
            return 2
        actual = hash_files(root, list(expected))
        if actual != expected:
            print("doctor: oracle changed; frozen tests were edited", file=sys.stderr)
            return 1
        print("oracle: unchanged (%s files)" % len(expected))
        return 0
    owned = [p.strip() for p in args.owned.split(",") if p.strip()]
    changed = [p.strip() for p in args.changed.split(",") if p.strip()]
    if owned and changed:
        escaped = [p for p in changed if not any(p == o or p.startswith(o.rstrip("/") + "/") for o in owned)]
        if escaped:
            print("doctor: owned-path escape: %s" % ", ".join(escaped), file=sys.stderr)
            return 1
        print("owned paths: ok")
        return 0
    state, detail = baseline(root)
    print("stack: %s" % detect(root))
    print("baseline: %s (%s)" % (state, detail))
    return 0 if state == "green" or not args.require_green else 1


if __name__ == "__main__":
    sys.exit(main())
