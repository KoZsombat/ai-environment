#!/usr/bin/env python3
"""Deterministic PR-size gate for the code-review skill.

usage: pr_size.py [--base REF] [--head REF] [--max LINES] [--exception REASON]

Counts `git diff --numstat base...head` insertions + deletions, tests included.
Excludes binary entries, common lockfiles, generated paths/files, docs,
migrations and `docs/evidence/**`:
- lockfiles: package-lock.json, npm-shrinkwrap.json, bun.lock[b], yarn.lock,
  pnpm-lock.yaml, Cargo.lock, go.sum, go.work.sum, composer.lock,
  Gemfile.lock, poetry.lock, uv.lock, Pipfile.lock, flake.lock, pubspec.lock,
  Podfile.lock, mix.lock, gradle.lockfile, and any `*.lock`
- generated dirs: dist, build, coverage, node_modules, out, .next, .nuxt,
  .svelte-kit, .parcel-cache, __pycache__, .pytest_cache, target, vendor
- generated files: `*.min.*`, `*.map`, `*.generated.*`, `*.pb.go`,
  `*_pb2.py`
- binaries: numstat `-` entries (counted as excluded files, 0 lines)
- docs: `docs/**`, markdown/text extensions and doc file names
- migrations: `migrations/`, `migration/`, `migrate/`, `alembic/` dirs and
  migration-named files
- evidence: `docs/evidence/**`

Breakdown buckets: production (code extensions), tests (test paths/names),
other (remaining non-code files).

Exit codes: 0 at or under --max (or over with a documented --exception
reason), 1 over the limit, 2 error.
"""
import argparse
import fnmatch
import os
import subprocess
import sys
from collections import defaultdict

DEFAULT_MAX = 1000
DEFAULT_BASES = ("origin/main", "origin/master", "main", "master")

LOCKFILES = {
    "package-lock.json",
    "npm-shrinkwrap.json",
    "bun.lock",
    "bun.lockb",
    "yarn.lock",
    "pnpm-lock.yaml",
    "Cargo.lock",
    "go.sum",
    "go.work.sum",
    "composer.lock",
    "Gemfile.lock",
    "poetry.lock",
    "uv.lock",
    "Pipfile.lock",
    "flake.lock",
    "pubspec.lock",
    "Podfile.lock",
    "mix.lock",
    "gradle.lockfile",
}

GENERATED_DIRS = {
    "dist",
    "build",
    "coverage",
    "node_modules",
    "out",
    ".next",
    ".nuxt",
    ".svelte-kit",
    ".parcel-cache",
    "__pycache__",
    ".pytest_cache",
    "target",
    "vendor",
}

GENERATED_PATTERNS = (
    "*.min.*",
    "*.map",
    "*.generated.*",
    "*.pb.go",
    "*_pb2.py",
)

EVIDENCE_PREFIX = "docs/evidence/"
MIGRATION_DIRS = {"migrations", "migration", "migrate", "alembic"}
MIGRATION_PATTERNS = (
    "*migration*.sql",
    "*migration*.py",
    "*migration*.js",
    "*migration*.ts",
    "*migration*.rb",
    "*migration*.go",
    "*migration*.php",
    "*migration*.java",
    "*migration*.kt",
    "v[0-9]*__*.sql",
)

CODE_EXTS = {
    ".py", ".sh", ".bash", ".zsh", ".js", ".mjs", ".cjs", ".jsx", ".ts",
    ".tsx", ".go", ".rs", ".java", ".kt", ".kts", ".rb", ".php", ".c", ".h",
    ".cc", ".cpp", ".cxx", ".hpp", ".hh", ".cs", ".swift", ".scala", ".ex",
    ".exs", ".lua", ".pl", ".r", ".dart", ".vue", ".svelte", ".html", ".htm",
    ".css", ".scss", ".sass", ".less", ".sql", ".proto", ".graphql", ".gql",
    ".zig", ".nim", ".clj", ".fs", ".elm", ".m", ".mm",
}

DOC_EXTS = {".md", ".mdx", ".rst", ".txt", ".adoc"}
DOC_NAMES = {"readme", "changelog", "license", "notice", "authors", "contributing"}


class SizeError(Exception):
    """Fatal setup or git error (exit 2)."""


def git(*args):
    proc = subprocess.run(
        ["git", *args], capture_output=True, text=True, errors="replace"
    )
    if proc.returncode != 0:
        message = proc.stderr.strip() or proc.stdout.strip() or "unknown git error"
        raise SizeError(f"git {' '.join(args)}: {message}")
    return proc.stdout


def resolves(ref):
    proc = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
        capture_output=True,
        text=True,
    )
    return proc.returncode == 0 and proc.stdout.strip() != ""


def parse_numstat(text):
    """Yield (path, additions, deletions, binary) from git numstat output."""
    for line in text.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t", 2)
        if len(parts) != 3:
            continue
        adds, dels, path = parts
        if path.startswith('"') and path.endswith('"'):
            path = path[1:-1]
        binary = adds == "-" and dels == "-"
        yield (
            path,
            None if binary else int(adds),
            None if binary else int(dels),
            binary,
        )


def classify(path, binary):
    """Return (bucket, reason); bucket is excluded or a breakdown bucket."""
    clean = path.replace("\\", "/")
    parts = clean.split("/")
    name = parts[-1]
    lower_name = name.lower()
    if binary:
        return "excluded", "binary"
    if clean.startswith(EVIDENCE_PREFIX):
        return "excluded", "evidence"
    if name in LOCKFILES or name.endswith(".lock"):
        return "excluded", "lockfile"
    if any(part in GENERATED_DIRS for part in parts[:-1]):
        return "excluded", "generated"
    if any(fnmatch.fnmatch(name, pattern) for pattern in GENERATED_PATTERNS):
        return "excluded", "generated"
    lower_parts = [part.lower() for part in parts[:-1]]
    ext = os.path.splitext(lower_name)[1]
    if clean.startswith("docs/") or ext in DOC_EXTS or lower_name in DOC_NAMES:
        return "excluded", "docs"
    if any(part in MIGRATION_DIRS for part in lower_parts) or any(
        fnmatch.fnmatch(lower_name, pattern) for pattern in MIGRATION_PATTERNS
    ):
        return "excluded", "migration"
    if any(part in {"test", "tests", "__tests__", "__specs__"} for part in lower_parts):
        return "tests", None
    stem_markers = ("test_", "_test.", ".test.", "_spec.", ".spec.")
    if lower_name.startswith("test_") or any(
        marker in lower_name for marker in stem_markers[1:]
    ):
        return "tests", None
    if lower_name.endswith("test.java") or lower_name.endswith("tests.swift"):
        return "tests", None
    if ext in CODE_EXTS:
        return "production", None
    return "other", None


def collect_commits(base, head):
    """Return chronological [(short_hash, subject, counted_lines)]."""
    merge_base = git("merge-base", base, head).strip()
    log = git(
        "log", "--no-merges", "--reverse", "--format=@@@%h%x09%s", "--numstat",
        f"{merge_base}..{head}",
    )
    commits = []
    current = None
    for line in log.splitlines():
        if line.startswith("@@@"):
            header = line[3:]
            short, _, subject = header.partition("\t")
            current = [short, subject, 0]
            commits.append(current)
            continue
        if current is None:
            continue
        for _path, adds, dels, binary in parse_numstat(line):
            if binary:
                continue
            bucket, _reason = classify(_path, False)
            if bucket != "excluded":
                current[2] += adds + dels
    return [(short, subject, lines) for short, subject, lines in commits]


def build_split_options(path_sizes, commit_sizes, total, limit):
    """Return 2-3 concrete, deterministic split options for an over-limit diff."""
    excess = total - limit
    options = []

    def add(text):
        if text not in options:
            options.append(text)

    ordered = sorted(path_sizes.items(), key=lambda item: (-item[1], item[0]))

    # 1. Path slice: move the largest paths until the remainder fits the limit.
    picked, removed = [], 0
    for path, lines in ordered:
        if removed >= excess:
            break
        picked.append((path, lines))
        removed += lines
    if picked and len(picked) < len(ordered) and total - removed <= limit:
        names = ", ".join(path for path, _ in picked[:4])
        if len(picked) > 4:
            names += f" (+{len(picked) - 4} more)"
        add(
            f"Path slice: move {names} ({removed} lines) to a follow-up PR; "
            f"the rest ({total - removed} lines) stays under {limit}."
        )
    elif ordered:
        largest_path, largest_lines = ordered[0]
        add(
            f"Split {largest_path} ({largest_lines} lines) by behavior or hunk "
            f"groups; no path slice leaves a non-empty diff under {limit}."
        )

    # 2. Directory slice: group paths by top-level directory.
    dirs = defaultdict(int)
    for path, lines in path_sizes.items():
        dirs[path.split("/")[0] if "/" in path else "(root)"] += lines
    ordered_dirs = sorted(dirs.items(), key=lambda item: (-item[1], item[0]))
    dir_picked, dir_removed = [], 0
    for name, lines in ordered_dirs:
        if dir_removed >= excess:
            break
        dir_picked.append((name, lines))
        dir_removed += lines
    if dir_picked and len(dir_picked) < len(ordered_dirs) and total - dir_removed <= limit:
        names = ", ".join(f"{name}/" if name != "(root)" else name for name, _ in dir_picked)
        add(
            f"Directory slice: move {names} ({dir_removed} lines) to a follow-up "
            f"PR; the rest ({total - dir_removed} lines) stays under {limit}."
        )

    # 3. Commit slices and stacked PRs.
    if len(commit_sizes) >= 2:
        suffix, suffix_lines = [], 0
        for commit in reversed(commit_sizes):
            if suffix_lines >= excess:
                break
            suffix.append(commit)
            suffix_lines += commit[2]
        suffix.reverse()
        if suffix and len(suffix) < len(commit_sizes) and total - suffix_lines <= limit:
            first, last = suffix[0][0], suffix[-1][0]
            hashes = first if first == last else f"{first}..{last}"
            add(
                f"Commit slice: move commits {hashes} ({suffix_lines} lines) to "
                f"a follow-up PR; the remaining {len(commit_sizes) - len(suffix)} "
                f"commits ({total - suffix_lines} lines) stay."
            )

        stack, stack_lines = [], 0
        for commit in commit_sizes:
            if stack_lines + commit[2] > limit and stack:
                break
            stack.append(commit)
            stack_lines += commit[2]
        if stack and len(stack) < len(commit_sizes):
            first, last = stack[0][0], stack[-1][0]
            hashes = first if first == last else f"{first}..{last}"
            rest_lines = total - stack_lines
            overflow = " (split the remaining stack further if needed)" if rest_lines > limit else ""
            add(
                f"Stacked PRs: PR 1 = commits {hashes} ({stack_lines} lines), "
                f"PR 2 = the remaining {len(commit_sizes) - len(stack)} commits "
                f"({rest_lines} lines) stacked on top{overflow}."
            )
    elif len(commit_sizes) == 1 and commit_sizes[0][2] > limit:
        short, _subject, lines = commit_sizes[0]
        add(
            f"Split commit {short} ({lines} lines) into stacked commits along "
            f"the path slices above."
        )

    # Keep at least two options when possible.
    if len(options) < 2 and ordered:
        largest_path, largest_lines = ordered[0]
        add(
            f"Split {largest_path} ({largest_lines} lines) by behavior or hunk "
            f"groups into reviewable slices under {limit}."
        )
    if len(options) < 2:
        add(
            f"Split the diff into slices under {limit} lines by feature or "
            f"behavior boundary."
        )
    return options[:3]


def run(args):
    base = args.base
    if not base:
        for candidate in DEFAULT_BASES:
            if resolves(candidate):
                base = candidate
                break
        if not base:
            raise SizeError(
                "no base ref found (tried " + ", ".join(DEFAULT_BASES) + "); pass --base"
            )
    head = args.head or "HEAD"
    for ref in (base, head):
        if not resolves(ref):
            raise SizeError(f"ref does not resolve to a commit: {ref}")
    if args.max < 0:
        raise SizeError("--max must be zero or positive")

    try:
        diff_text = git("diff", "--numstat", f"{base}...{head}")
        commits = collect_commits(base, head)
    except SizeError:
        raise

    bucket_lines = {"production": 0, "tests": 0, "other": 0}
    bucket_files = {"production": 0, "tests": 0, "other": 0}
    excluded_lines = 0
    excluded_files = 0
    excluded_by_reason = defaultdict(lambda: [0, 0])  # reason -> [lines, files]
    path_sizes = {}
    files_total = 0
    insertions = 0
    deletions = 0

    for path, adds, dels, binary in parse_numstat(diff_text):
        files_total += 1
        bucket, reason = classify(path, binary)
        lines = 0 if binary else adds + dels
        if bucket == "excluded":
            excluded_lines += lines
            excluded_files += 1
            excluded_by_reason[reason][0] += lines
            excluded_by_reason[reason][1] += 1
            continue
        bucket_lines[bucket] += lines
        bucket_files[bucket] += 1
        if not binary:
            insertions += adds
            deletions += dels
        path_sizes[path] = lines

    total = sum(bucket_lines.values())
    limit = args.max

    print(
        f"PR size: base={base} head={head} commits={len(commits)} "
        f"files={files_total} limit={limit}"
    )
    print(
        f"Changed lines: {total} (insertions {insertions} + deletions {deletions}; "
        f"tests {bucket_lines['tests']} included)"
    )
    print("Breakdown:")
    for bucket in ("production", "tests", "other"):
        print(
            f"  {bucket}: {bucket_lines[bucket]} lines "
            f"({bucket_files[bucket]} files)"
        )
    excluded_detail = ", ".join(
        f"{reason} {excluded_by_reason[reason][0]} lines/{excluded_by_reason[reason][1]} files"
        for reason in sorted(excluded_by_reason)
    )
    detail = f" ({excluded_detail})" if excluded_detail else ""
    print(f"  excluded: {excluded_lines} lines ({excluded_files} files){detail}")

    if path_sizes:
        ordered_paths = sorted(path_sizes.items(), key=lambda item: (-item[1], item[0]))
        shown = ordered_paths[:12]
        suffix = f" (top {len(shown)} of {len(ordered_paths)})" if len(ordered_paths) > len(shown) else ""
        print(f"By path{suffix}:")
        for path, lines in shown:
            print(f"  {lines} lines  {path}")
    if commits:
        print("By commit:")
        for short, subject, lines in commits:
            print(f"  {lines} lines  {short} {subject}")

    if total <= limit:
        print(f"PASS: {total} changed lines <= limit {limit} ({limit - total} under).")
        return 0

    over_by = total - limit
    exception = (args.exception or "").strip()
    if exception:
        print(
            f"EXCEPTION size:exception: {exception} "
            f"({total} changed lines over limit {limit} by {over_by})."
        )
        print("PASS: over-limit diff allowed by documented size:exception reason.")
        return 0

    print(f"FAIL: {total} changed lines exceeds limit {limit} by {over_by}.")
    options = build_split_options(path_sizes, commits, total, limit)
    print("Split options:")
    for index, option in enumerate(options, 1):
        print(f"  {index}. {option}")
    print(
        'Or document `size:exception: <reason>` in the PR body or spec and '
        're-run with --exception "<reason>" if the size is inherent.'
    )
    return 1


def main():
    parser = argparse.ArgumentParser(
        description="Deterministic PR-size gate for the code-review skill."
    )
    parser.add_argument(
        "--base",
        help="base ref (default: first of origin/main, origin/master, main, master)",
    )
    parser.add_argument("--head", default="HEAD", help="head ref (default: HEAD)")
    parser.add_argument(
        "--max",
        type=int,
        default=DEFAULT_MAX,
        help=f"maximum changed lines (default: {DEFAULT_MAX})",
    )
    parser.add_argument(
        "--exception",
        help="documented size:exception reason from the PR body or spec",
    )
    args = parser.parse_args()
    try:
        return run(args)
    except SizeError as error:
        print(f"pr_size: error: {error}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
