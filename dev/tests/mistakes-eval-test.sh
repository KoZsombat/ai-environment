#!/bin/sh
# Every active mistakes row names an eval case or a no-eval reason; eval case
# ids are unique and the retro skill states the rule.
# usage: sh dev/tests/mistakes-eval-test.sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}

exec "$PYTHON" - "$ROOT" <<'PY'
import json
import pathlib
import re
import shutil
import sys
import tempfile

root = pathlib.Path(sys.argv[1])
HEADER = ["mistake", "enforcer", "level", "replay proof", "status", "eval"]
CASE_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")
NO_EVAL = re.compile(r"^no-eval:\s*(\S.*)$")

def cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]

def load_cases(path):
    ids = set()
    problems = []
    if not path.is_file():
        return ids, [f"{path}: missing eval cases"]
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            case = json.loads(line)
        except json.JSONDecodeError as error:
            problems.append(f"cases line {number}: {error}")
            continue
        case_id = case.get("id")
        if not isinstance(case_id, str) or not case_id:
            problems.append(f"cases line {number}: missing id")
            continue
        if case_id in ids:
            problems.append(f"cases line {number}: duplicate id {case_id}")
        ids.add(case_id)
        if not case.get("task") or not case.get("check"):
            problems.append(f"{case_id}: task and check are required")
    return ids, problems

def validate(docs_path, cases_path):
    ids, problems = load_cases(cases_path)
    lines = docs_path.read_text(encoding="utf-8").splitlines()
    header_at = -1
    rows = 0
    for number, line in enumerate(lines, 1):
        if not line.strip().startswith("|"):
            if header_at >= 0:
                break
            continue
        row = cells(line)
        if tuple(cell.lower() for cell in row) == tuple(HEADER):
            header_at = number
            continue
        if header_at < 0:
            continue
        if all(re.fullmatch(r":?-+:?", cell) for cell in row):
            continue
        rows += 1
        if len(row) != len(HEADER):
            problems.append(f"mistakes line {number}: expected {len(HEADER)} cells, found {len(row)}")
            continue
        if any(not cell for cell in row):
            problems.append(f"mistakes line {number}: empty cell")
            continue
        if row[4].lower() != "active":
            continue
        value = row[5]
        match = NO_EVAL.fullmatch(value)
        if match:
            if len(match.group(1).split()) < 2:
                problems.append(f"mistakes line {number}: no-eval reason must be specific: {value!r}")
        elif CASE_ID.fullmatch(value):
            if value not in ids:
                problems.append(f"mistakes line {number}: unknown eval case id {value!r}")
        else:
            problems.append(
                f"mistakes line {number}: active row needs an eval case id or 'no-eval: <reason>': {value!r}"
            )
    if header_at < 0:
        problems.append("mistakes: missing header with an eval column")
    elif rows == 0:
        problems.append("mistakes: no rows")
    return problems

def section(text, heading):
    lines = text.splitlines()
    out = []
    inside = False
    for line in lines:
        if line.startswith("## "):
            if inside:
                break
            inside = line.startswith(heading)
        elif inside:
            out.append(line)
    return "\n".join(out)

def skill_problems(path):
    text = path.read_text(encoding="utf-8")
    problems = []
    for heading in ("## 3.", "## 7."):
        body = section(text, heading)
        if "eval/cases.jsonl" not in body:
            problems.append(f"SKILL.md {heading}: missing eval/cases.jsonl rule")
        if "no-eval:" not in body:
            problems.append(f"SKILL.md {heading}: missing no-eval rule")
    return problems

docs = root / "docs" / "mistakes.md"
cases = root / "dev" / "eval" / "cases.jsonl"
problems = validate(docs, cases) + skill_problems(root / "skills" / "retro" / "SKILL.md")

# Self-test: the gate must reject a missing eval, an unknown id and a duplicate id.
with tempfile.TemporaryDirectory(prefix="mistakes-eval-") as tmp:
    tmp = pathlib.Path(tmp)
    shutil.copy(cases, tmp / "cases.jsonl")
    header = "| mistake | enforcer | level | replay proof | status | eval |\n| --- | --- | --- | --- | --- | --- |\n"
    good = tmp / "good.md"
    good.write_text(header + "| x | enforcer | test | `true` | active | t6-enforce |\n", encoding="utf-8")
    if validate(good, tmp / "cases.jsonl"):
        problems.append("self-test: a valid active row was rejected")
    missing = tmp / "missing.md"
    missing.write_text(header + "| x | enforcer | test | `true` | active | - |\n", encoding="utf-8")
    if not validate(missing, tmp / "cases.jsonl"):
        problems.append("self-test: an invalid eval value was accepted")
    unknown = tmp / "unknown.md"
    unknown.write_text(header + "| x | enforcer | test | `true` | active | no-such-case |\n", encoding="utf-8")
    if not validate(unknown, tmp / "cases.jsonl"):
        problems.append("self-test: an unknown case id was accepted")
    duplicate = tmp / "duplicate.jsonl"
    text = (tmp / "cases.jsonl").read_text(encoding="utf-8")
    first = next(line for line in text.splitlines() if line.strip())
    duplicate.write_text(text + first + "\n", encoding="utf-8")
    if not validate(good, duplicate):
        problems.append("self-test: a duplicate case id was accepted")

if problems:
    for problem in problems:
        print(f"FAIL  {problem}")
    raise SystemExit(1)
print(f"ok    active rows linked to eval cases or no-eval reasons; {len(load_cases(cases)[0])} unique case ids")
PY
