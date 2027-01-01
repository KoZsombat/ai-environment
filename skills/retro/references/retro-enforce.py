#!/usr/bin/env python3
"""Deterministic half of retro's enforce mode.

Detects a repo's linter, authors a portable rule with its ratchet baseline,
proves a rule by replaying the original diff backwards, validates the
docs/mistakes.md record, and drafts reflect proposals. No network, no writes
outside the paths named below.

usage:
  retro-enforce.py detect [DIR]
  retro-enforce.py author --repo DIR --slug NAME --pattern REGEX --replacement TEXT [--message TEXT]
  retro-enforce.py prove --repo DIR --check CMD [--rev REV] [--path PATHS]
  retro-enforce.py record --file PATH
  retro-enforce.py reflect [--repo DIR] [--changed PATH] [--mistake TEXT] [--ablate]
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

STOP_STACKS = {
    "ruby": "rubocop",
    "php": "phpstan",
    "java": "checkstyle",
    "kotlin": "detekt",
    "swift": "swiftlint",
    "csharp": "roslyn analyzers",
    "elixir": "credo",
    "haskell": "hlint",
}


def run(command: list[str], cwd: pathlib.Path, stdin: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        command,
        cwd=cwd,
        input=stdin,
        capture_output=True,
        text=True,
        env={key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
    )


def read(path: pathlib.Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def first(root: pathlib.Path, *names: str) -> str:
    for name in names:
        if (root / name).exists():
            return name
    return ""


def glob_first(root: pathlib.Path, *patterns: str) -> str:
    for pattern in patterns:
        hits = sorted(root.glob(pattern))
        if hits:
            return hits[0].name
    return ""


def detect(root: pathlib.Path) -> dict[str, str]:
    js = first(root, "package.json", "tsconfig.json") or glob_first(
        root, "eslint.config.*", ".eslintrc*", "biome.json", "biome.jsonc"
    )
    py = first(
        root,
        "pyproject.toml",
        "setup.py",
        "setup.cfg",
        "ruff.toml",
        ".ruff.toml",
        ".flake8",
        "tox.ini",
        "requirements.txt",
    ) or glob_first(root, "*.py")
    go = first(root, "go.mod", "go.sum") or glob_first(root, "*.go")
    rust = first(root, "Cargo.toml") or glob_first(root, "*.rs")

    if js:
        biome = first(root, "biome.json", "biome.jsonc")
        if biome:
            return result("js", "biome", biome, "use", biome)
        eslint = glob_first(root, "eslint.config.*", ".eslintrc*")
        package = read(root / "package.json")
        if not eslint and '"eslint"' in package:
            eslint = "package.json"
        if eslint:
            return result("js", "eslint", eslint, "use", eslint)
        return result("js", "eslint", "", "propose", js)

    if py:
        ruff = first(root, "ruff.toml", ".ruff.toml")
        if ruff:
            return result("python", "ruff", ruff, "use", ruff)
        pyproject = read(root / "pyproject.toml")
        if "[tool.ruff" in pyproject:
            return result("python", "ruff", "pyproject.toml", "use", "[tool.ruff]")
        if (root / ".flake8").exists():
            return result("python", "flake8", ".flake8", "use", ".flake8")
        for name in ("setup.cfg", "tox.ini"):
            text = read(root / name)
            if "[flake8]" in text:
                return result("python", "flake8", name, "use", "[flake8]")
        return result("python", "ruff", "", "propose", py)

    if go:
        staticcheck = first(root, ".staticcheck.conf", "staticcheck.conf")
        if staticcheck:
            return result("go", "staticcheck", staticcheck, "use", staticcheck)
        return result("go", "go vet", "go.mod", "use", "go.mod")

    if rust:
        clippy = first(root, "clippy.toml", ".clippy.toml")
        if clippy:
            return result("rust", "clippy", clippy, "use", clippy)
        return result("rust", "clippy", "Cargo.toml", "use", "Cargo.toml")

    others = {
        "ruby": ("Gemfile", "*.rb"),
        "php": ("composer.json", "*.php"),
        "java": ("pom.xml", "build.gradle"),
        "kotlin": ("build.gradle.kts", "*.kt"),
        "swift": ("Package.swift", "*.swift"),
        "csharp": ("*.csproj", "*.sln"),
        "elixir": ("mix.exs", "*.ex"),
        "haskell": ("stack.yaml", "*.cabal"),
    }
    for stack, (marker, pattern) in others.items():
        found = first(root, marker) or glob_first(root, pattern)
        if found:
            return result(stack, STOP_STACKS[stack], "", "stop", found)

    return result("unknown", "none", "", "stop", "no stack marker")


def result(stack: str, linter: str, config: str, action: str, evidence: str) -> dict[str, str]:
    return {
        "stack": stack,
        "linter": linter,
        "config": config or "none",
        "action": action,
        "evidence": evidence,
    }


def cmd_detect(args: argparse.Namespace) -> int:
    found = detect(pathlib.Path(args.dir).resolve())
    print(f"stack: {found['stack']}")
    print(f"linter: {found['linter']}")
    print(f"config: {found['config']}")
    print(f"action: {found['action']}")
    print(f"evidence: {found['evidence']}")
    return 0


def shquote(text: str) -> str:
    return "'" + text.replace("'", "'\\''") + "'"


def matches(root: pathlib.Path, pattern: str, skip: tuple[str, ...]) -> list[str]:
    """Return `path:line:text` hits, excluding the rule's own files."""
    inside = run(["git", "-C", str(root), "rev-parse", "--git-dir"], root)
    if inside.returncode == 0:
        command = ["git", "-C", str(root), "grep", "-nE", "-e", pattern, "--", "."]
        command += [f":(exclude){name}" for name in skip]
        done = run(command, root)
        if done.returncode not in (0, 1):
            return []
        return [line for line in done.stdout.splitlines() if line]
    command = ["grep", "-rnE", "-e", pattern, "."]
    for name in skip:
        command.append(f"--exclude={name}")
    command.append("--exclude-dir=.git")
    done = run(command, root)
    if done.returncode not in (0, 1):
        return []
    return [line for line in done.stdout.splitlines() if line]


RULE_TEMPLATE = """#!/bin/sh
# Generated by retro enforce. Target: {linter} ({config}).
# Rule: {message}
# Replacement: {replacement}
# Ratchet: a pass may shrink the baseline, never grow it.
set -eu
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_PREFIX
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
BASE="$ROOT/{base}"
PATTERN={pattern_q}
MESSAGE={message_q}
cd "$ROOT"
if git rev-parse --git-dir >/dev/null 2>&1; then
  found=$(git grep -nE -e "$PATTERN" -- . ':(exclude){rule}' ':(exclude){base}' 2>/dev/null || true)
else
  found=$(grep -rnE -e "$PATTERN" . --exclude={rule_name} --exclude={base_name} --exclude-dir=.git 2>/dev/null || true)
fi
if [ -z "$found" ]; then
  current=0
else
  current=$(printf '%s\\n' "$found" | wc -l | tr -d ' ')
fi
known=0
if [ -f "$BASE" ]; then
  known=$(grep -c . "$BASE" 2>/dev/null || true)
  [ -n "$known" ] || known=0
fi
if [ "$current" -gt "$known" ]; then
  echo "rule {slug}: $current occurrence(s), baseline $known" >&2
  echo "$MESSAGE" >&2
  printf '%s\\n' "$found" | while IFS= read -r hit; do
    [ -n "$hit" ] || continue
    grep -qxF -- "$hit" "$BASE" 2>/dev/null || printf 'new: %s\\n' "$hit" >&2
  done
  exit 1
fi
if [ "$current" -eq 0 ]; then
  : > "$BASE"
else
  printf '%s\\n' "$found" > "$BASE"
fi
"""


def cmd_author(args: argparse.Namespace) -> int:
    root = pathlib.Path(args.repo).resolve()
    slug = args.slug
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
        print(f"author: slug must be lower-case and hyphenated: {slug}", file=sys.stderr)
        return 1
    message = args.message or f"use {args.replacement} instead"
    if args.replacement not in message:
        print("author: the message must name the replacement", file=sys.stderr)
        return 1
    rule_rel = f"scripts/retro/{slug}.sh"
    base_rel = f"scripts/retro/{slug}.baseline"
    rule_path = root / rule_rel
    base_path = root / base_rel
    rule_path.parent.mkdir(parents=True, exist_ok=True)

    detected = detect(root)
    body = RULE_TEMPLATE.format(
        linter=detected["linter"],
        config=detected["config"],
        message=message,
        replacement=args.replacement,
        base=base_rel,
        pattern_q=shquote(args.pattern),
        message_q=shquote(message),
        rule=rule_rel,
        rule_name=f"{slug}.sh",
        base_name=f"{slug}.baseline",
        slug=slug,
    )
    rule_path.write_text(body, encoding="utf-8")

    if not base_path.exists():
        hits = matches(root, args.pattern, (rule_rel, base_rel))
        base_path.write_text("\n".join(hits) + ("\n" if hits else ""), encoding="utf-8")
        seeded = len(hits)
    else:
        seeded = len(base_path.read_text(encoding="utf-8").splitlines())

    print(f"rule: {rule_rel}")
    print(f"baseline: {base_rel}")
    print(f"target: {detected['linter']} ({detected['config']})")
    print(f"message: {message}")
    print(f"known: {seeded}")
    return 0


def git(cwd: pathlib.Path, *args: str, stdin: str | None = None) -> subprocess.CompletedProcess:
    return run(["git", "-C", str(cwd), *args], cwd, stdin)


def copy_tree(source: pathlib.Path, target: pathlib.Path) -> None:
    shutil.copytree(source, target, symlinks=True)


def cmd_prove(args: argparse.Namespace) -> int:
    repo = pathlib.Path(args.repo).resolve()
    rev = args.rev
    paths = args.path or []
    diff = git(repo, "diff", "--binary", f"{rev}^", rev, "--", *paths)
    if diff.returncode != 0:
        print(f"prove: cannot diff {rev}^..{rev}: {diff.stderr.strip()}", file=sys.stderr)
        return 1
    if not diff.stdout.strip():
        print(f"prove: {rev}^..{rev} is empty; nothing to replay", file=sys.stderr)
        return 1

    ok = True
    with tempfile.TemporaryDirectory(prefix="retro-prove-") as tmp:
        tmp_root = pathlib.Path(tmp)
        broken = tmp_root / "broken"
        fixed = tmp_root / "fixed"
        copy_tree(repo, broken)
        copy_tree(repo, fixed)

        applied = git(broken, "apply", "-R", "--binary", "-", stdin=diff.stdout)
        if applied.returncode != 0:
            print(f"prove: git apply -R failed: {applied.stderr.strip()}", file=sys.stderr)
            return 1
        check = ["sh", "-c", args.check]
        red = run(check, broken)
        if red.returncode == 0:
            print("prove: reverse-applied tree passed the check; the rule proves nothing", file=sys.stderr)
            print("prove: FAIL", file=sys.stderr)
            ok = False
        else:
            print(f"prove: reverse-applied tree: exit {red.returncode} (expected non-zero)")

        green = run(check, fixed)
        if green.returncode != 0:
            print("prove: fixed tree failed the check", file=sys.stderr)
            print((green.stdout + green.stderr).strip()[-2000:], file=sys.stderr)
            ok = False
        else:
            print("prove: fixed tree: exit 0")

    print("prove: pass" if ok else "prove: FAIL")
    return 0 if ok else 1


HEADER = ("mistake", "enforcer", "level", "replay proof", "status", "eval")
CASE_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")
NO_EVAL = re.compile(r"^no-eval:\s*(\S.*)$")


def cells(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def case_ids(path: pathlib.Path) -> set[str] | None:
    """Load eval case ids from the nearest eval/cases.jsonl or dev/eval/cases.jsonl, if any."""
    cases = None
    for parent in (path.resolve().parent, *path.resolve().parent.parents):
        for parts in (("eval", "cases.jsonl"), ("dev", "eval", "cases.jsonl")):
            candidate = parent.joinpath(*parts)
            if candidate.is_file():
                cases = candidate
                break
        if cases is not None:
            break
    if cases is None:
        return None
    ids: set[str] = set()
    for line in cases.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            case = json.loads(line)
        except json.JSONDecodeError:
            continue
        case_id = case.get("id")
        if isinstance(case_id, str):
            ids.add(case_id)
    return ids


def check_eval(value: str, ids: set[str] | None) -> str | None:
    """Return an error message when an active row's eval value is invalid."""
    match = NO_EVAL.fullmatch(value)
    if match:
        reason = match.group(1).strip()
        if len(reason.split()) < 2:
            return f"no-eval reason must be specific: {value!r}"
        return None
    if CASE_ID.fullmatch(value):
        if ids is not None and value not in ids:
            return f"unknown eval case id {value!r}"
        return None
    return f"eval must be an eval/cases.jsonl id or 'no-eval: <reason>': {value!r}"


def cmd_record(args: argparse.Namespace) -> int:
    path = pathlib.Path(args.file)
    if not path.is_file():
        print(f"record: missing {path}", file=sys.stderr)
        return 1
    ids = case_ids(path)
    lines = path.read_text(encoding="utf-8").splitlines()
    rows = 0
    header_at = -1
    for number, line in enumerate(lines, 1):
        if not line.strip().startswith("|"):
            continue
        row = cells(line)
        if tuple(cell.lower() for cell in row) == HEADER:
            header_at = number
            continue
        if header_at < 0:
            continue
        if all(re.fullmatch(r":?-+:?", cell) for cell in row):
            continue
        rows += 1
        if len(row) != len(HEADER):
            print(f"record: line {number}: expected {len(HEADER)} cells, found {len(row)}", file=sys.stderr)
            return 1
        for name, cell in zip(HEADER, row):
            if not cell:
                print(f"record: line {number}: empty {name} cell", file=sys.stderr)
                return 1
        if row[4].lower() == "active":
            problem = check_eval(row[5], ids)
            if problem:
                print(f"record: line {number}: {problem}", file=sys.stderr)
                return 1
    if header_at < 0:
        print(f"record: {path}: missing header: | {' | '.join(HEADER)} |", file=sys.stderr)
        return 1
    if rows == 0:
        print(f"record: {path}: no mistake rows", file=sys.stderr)
        return 1
    print(f"record: ok ({rows} row(s))")
    return 0


REMINDER = re.compile(r"\b(always|never|make sure|remember|prefer|should)\b", re.IGNORECASE)


def cmd_reflect(args: argparse.Namespace) -> int:
    repo = pathlib.Path(args.repo).resolve()
    proposals: list[str] = []
    record_text = read(repo / "docs/mistakes.md").lower()

    for mistake in args.mistake or []:
        if mistake.lower() not in record_text:
            proposals.append(
                f"add a gate for '{mistake}': no row in docs/mistakes.md; "
                f"author one rule and record its replay proof"
            )

    for changed in args.changed or []:
        path = repo / changed
        if not path.is_file():
            continue
        for number, line in enumerate(read(path).splitlines(), 1):
            if REMINDER.search(line):
                proposals.append(
                    f"replace the reminder at {changed}:{number} with a check that fails "
                    f"on the mistake, or delete the line if a check already exists"
                )
                break

    if not proposals:
        print("reflect: no proposals; the touched files have no unenforced reminders")
    else:
        print("reflect: advisory proposals, nothing applied")
        for index, proposal in enumerate(proposals[:3], 1):
            print(f"proposal {index}: {proposal}")
        print("approval required: answer y/N for each proposal before editing anything")
    if args.ablate:
        print("ablation: on request only; an ablation compares the rule against no rule and needs replicates")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    detect_parser = sub.add_parser("detect")
    detect_parser.add_argument("dir", nargs="?", default=".")
    detect_parser.set_defaults(func=cmd_detect)

    author_parser = sub.add_parser("author")
    author_parser.add_argument("--repo", required=True)
    author_parser.add_argument("--slug", required=True)
    author_parser.add_argument("--pattern", required=True)
    author_parser.add_argument("--replacement", required=True)
    author_parser.add_argument("--message", default="")
    author_parser.set_defaults(func=cmd_author)

    prove_parser = sub.add_parser("prove")
    prove_parser.add_argument("--repo", required=True)
    prove_parser.add_argument("--check", required=True)
    prove_parser.add_argument("--rev", default="HEAD")
    prove_parser.add_argument("--path", action="append", default=[])
    prove_parser.set_defaults(func=cmd_prove)

    record_parser = sub.add_parser("record")
    record_parser.add_argument("--file", required=True)
    record_parser.set_defaults(func=cmd_record)

    reflect_parser = sub.add_parser("reflect")
    reflect_parser.add_argument("--repo", default=".")
    reflect_parser.add_argument("--changed", action="append", default=[])
    reflect_parser.add_argument("--mistake", action="append", default=[])
    reflect_parser.add_argument("--ablate", action="store_true")
    reflect_parser.set_defaults(func=cmd_reflect)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
