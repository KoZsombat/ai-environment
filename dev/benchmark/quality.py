#!/usr/bin/env python3
"""Static code-quality indicators for the two benchmark apps."""

from __future__ import annotations

import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent
RUNS = ROOT / "runs"
LABELS = ["vanilla", "environment"]
SKIP = {"node_modules", ".next", ".git", "data", "dist-test"}
SOURCE_SUFFIXES = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}


def is_test(path: pathlib.Path) -> bool:
    name = path.name
    return (
        "test" in path.parts
        or ".test." in name
        or ".spec." in name
    )


def metrics(label: str) -> dict:
    app = RUNS / label / "app"
    source_files = test_files = 0
    source_lines = test_lines = 0
    any_count = suppressions = todos = console_logs = 0
    test_cases = 0
    largest = 0
    routes = 0
    transactions = 0

    for path in app.rglob("*"):
        if not path.is_file() or any(part in SKIP for part in path.parts):
            continue
        if path.suffix not in SOURCE_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        lines = text.splitlines()
        if path.name == "route.ts":
            routes += 1
        if is_test(path):
            test_files += 1
            test_lines += len(lines)
            test_cases += len(re.findall(r"\b(?:test|it)\s*\(", text))
        else:
            source_files += 1
            source_lines += len(lines)
            largest = max(largest, len(lines))
            any_count += len(re.findall(r":\s*any\b|<any>|as\s+any", text))
            suppressions += len(
                re.findall(r"@ts-ignore|@ts-expect-error|eslint-disable", text)
            )
            todos += len(re.findall(r"\bTODO\b|\bFIXME\b", text))
            console_logs += len(re.findall(r"console\.log\s*\(", text))
            transactions += len(re.findall(r"withTransaction|BEGIN\s+IMMEDIATE", text))

    package = {}
    package_path = app / "package.json"
    if package_path.exists():
        package = json.loads(package_path.read_text(encoding="utf-8"))
    deps = len(package.get("dependencies", {})) + len(
        package.get("devDependencies", {})
    )
    strict = False
    tsconfig = app / "tsconfig.json"
    if tsconfig.exists():
        strict = bool(re.search(r'"strict"\s*:\s*true', tsconfig.read_text(encoding="utf-8")))

    flags = any_count + suppressions + todos + console_logs
    return {
        "label": label,
        "sourceFiles": source_files,
        "sourceLines": source_lines,
        "testFiles": test_files,
        "testLines": test_lines,
        "testCases": test_cases,
        "testToSource": round(test_lines / source_lines, 2) if source_lines else 0,
        "any": any_count,
        "suppressions": suppressions,
        "todos": todos,
        "consoleLogs": console_logs,
        "flags": flags,
        "flagsPerKloc": round(flags / source_lines * 1000, 2) if source_lines else 0,
        "largestFile": largest,
        "apiRoutes": routes,
        "transactionSites": transactions,
        "dependencies": deps,
        "strict": strict,
    }


def main() -> None:
    data = {label: metrics(label) for label in LABELS}
    (ROOT / "quality.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    rows = [
        ("Source files", "sourceFiles"),
        ("Source lines", "sourceLines"),
        ("Test files", "testFiles"),
        ("Test cases", "testCases"),
        ("Test / source lines", "testToSource"),
        ("`any`", "any"),
        ("Suppressions", "suppressions"),
        ("TODO/FIXME", "todos"),
        ("console.log", "consoleLogs"),
        ("Flags per 1k source lines", "flagsPerKloc"),
        ("Largest source file", "largestFile"),
        ("API routes", "apiRoutes"),
        ("Transaction sites", "transactionSites"),
        ("Dependencies", "dependencies"),
        ("TypeScript strict", "strict"),
    ]
    print("| Metric | Vanilla | Environment |")
    print("| --- | --- | --- |")
    for name, key in rows:
        print(f"| {name} | {data['vanilla'][key]} | {data['environment'][key]} |")


if __name__ == "__main__":
    main()
