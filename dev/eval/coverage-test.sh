#!/bin/sh
# Every epic task T1-T12 has at least one eval case, ids are well formed and
# unique, and each case carries the task it proves.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
exec "$PYTHON" - "$ROOT/cases.jsonl" <<'PY'
import json
import re
import sys

REQUIRED = [f"T{number}" for number in range(1, 13)]
TASK_CASE = re.compile(r"^t(\d+)-[a-z0-9][a-z0-9-]*$")
LEGACY_CASE = re.compile(r"^e[0-9]+$")

path = sys.argv[1]
seen_ids: set[str] = set()
covered: dict[str, str] = {}
problems: list[str] = []
count = 0

with open(path, encoding="utf-8") as handle:
    for number, line in enumerate(handle, 1):
        line = line.strip()
        if not line:
            continue
        count += 1
        try:
            case = json.loads(line)
        except json.JSONDecodeError as error:
            problems.append(f"line {number}: {error}")
            continue
        case_id = case.get("id")
        if not isinstance(case_id, str) or not case_id:
            problems.append(f"line {number}: missing id")
            continue
        if case_id in seen_ids:
            problems.append(f"line {number}: duplicate id {case_id}")
        seen_ids.add(case_id)
        if not case.get("task") or not case.get("check"):
            problems.append(f"{case_id}: task and check are required")
        match = TASK_CASE.fullmatch(case_id)
        if match:
            task = case.get("task")
            expected = f"T{int(match.group(1))}"
            if task != expected:
                problems.append(f"{case_id}: task {task!r} must be {expected}")
            covered.setdefault(task, case_id)
        elif not LEGACY_CASE.fullmatch(case_id):
            problems.append(f"{case_id}: id must be t<n>-<slug> or e<n>")

missing = [task for task in REQUIRED if task not in covered]
for task in missing:
    problems.append(f"{task}: no eval case")

if problems:
    for problem in problems:
        print(f"FAIL  {problem}")
    raise SystemExit(1)

print(f"ok    {len(REQUIRED)} tasks covered by {count} cases")
PY
