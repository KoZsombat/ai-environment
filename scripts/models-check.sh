#!/bin/sh
# Validate the machine-readable role table in models.md.
#
# usage: sh scripts/models-check.sh [--probe]
#
# Checks the schema, that every role a skill declares exists, that fallback
# chains resolve without cycles, that diversity roles span two families, that
# the human tables agree, and that the README portability claim matches
# docs/dispatch.md.
#
# --probe is opt-in: it calls MODELS_PROBE_CMD <model> for every model and
# fails when one does not answer. verify.sh and install.sh never pass it.

set -eu
ROOT=${ROOT:-$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)}
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
exec "$PYTHON" - "$ROOT" "$@" <<'PY'
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
args = sys.argv[2:]
probe = "--probe" in args
unexpected = [arg for arg in args if arg != "--probe"]
if unexpected:
    print(f"usage: sh scripts/models-check.sh [--probe] (unexpected: {' '.join(unexpected)})", file=sys.stderr)
    raise SystemExit(2)

PROBE_TIMEOUT = 60
REQUIRED = ["role", "family", "model", "effort", "fallbacks", "diversity_required"]
EFFORTS = {"low", "standard", "high"}
ROLE = re.compile(r"^[a-z][a-z0-9-]*$")
SEPARATOR = re.compile(r"^:?-{3,}:?$")
FENCE = re.compile(r"^[ \t]*```")

errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def cells(line: str) -> list[str]:
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|"):
        text = text[:-1]
    return [cell.strip() for cell in text.split("|")]


models_path = root / "models.md"
if not models_path.is_file():
    fail("missing models.md")
    text = ""
else:
    text = models_path.read_text(encoding="utf-8")
lines = text.splitlines()

# --- the machine block --------------------------------------------------------
block: list[str] = []
inside = False
for line in lines:
    if not inside and re.match(r"^[ \t]*```models[ \t]*$", line):
        inside = True
        continue
    if inside:
        if FENCE.match(line):
            break
        block.append(line)

if not block:
    fail("models.md has no ```models fenced block")

roles: dict[str, dict] = {}
if block:
    rows = [line for line in block if line.strip() and not line.strip().startswith("#")]
    if not rows:
        fail("the ```models block is empty")
    else:
        header = cells(rows[0])
        if header != REQUIRED:
            fail("role table header must be: " + " | ".join(REQUIRED))
        else:
            for number, line in enumerate(rows[1:], 2):
                if all(SEPARATOR.match(cell) for cell in cells(line)):
                    continue
                values = cells(line)
                if len(values) != len(REQUIRED):
                    fail(f"role table row {number} has {len(values)} cells, expected {len(REQUIRED)}")
                    continue
                row = dict(zip(REQUIRED, values))
                name = row["role"]
                if not ROLE.match(name):
                    fail(f"role table row {number}: invalid role name {name!r}")
                    continue
                if name in roles:
                    fail(f"role table: duplicate role {name}")
                    continue
                if not row["family"] or row["family"].lower() == "unknown":
                    fail(f"{name}: family must be a real family, not {row['family']!r}")
                if not row["model"] or " " in row["model"]:
                    fail(f"{name}: model must be one token")
                if row["effort"] not in EFFORTS:
                    fail(f"{name}: effort {row['effort']!r} is not one of {', '.join(sorted(EFFORTS))}")
                if row["diversity_required"] not in {"true", "false"}:
                    fail(f"{name}: diversity_required must be true or false")
                chain = [] if row["fallbacks"] == "-" else [part.strip() for part in row["fallbacks"].split(",") if part.strip()]
                if row["fallbacks"] != "-" and not chain:
                    fail(f"{name}: fallbacks must be an ordered list or -")
                roles[name] = {
                    "family": row["family"],
                    "model": row["model"],
                    "effort": row["effort"],
                    "fallbacks": chain,
                    "diversity_required": row["diversity_required"] == "true",
                }

# --- fallback chains ----------------------------------------------------------
for name, row in roles.items():
    chain = row["fallbacks"]
    if len(chain) != len(set(chain)):
        fail(f"{name}: fallback chain repeats a role")
    for target in chain:
        if target == name:
            fail(f"{name}: fallback chain names itself")
        elif target not in roles:
            fail(f"{name}: fallback {target!r} is not a role in the table")

state: dict[str, int] = {}


def visit(name: str) -> None:
    state[name] = 1
    for target in roles[name]["fallbacks"]:
        if target not in roles:
            continue
        if state.get(target) == 1:
            fail(f"fallback chain cycles at {name} -> {target}")
        elif state.get(target, 0) == 0:
            visit(target)
    state[name] = 2


for name in roles:
    if state.get(name, 0) == 0:
        visit(name)

# --- diversity ----------------------------------------------------------------
diverse = [name for name, row in roles.items() if row["diversity_required"]]
if not diverse:
    fail("no role sets diversity_required: true")
else:
    families = {roles[name]["family"] for name in diverse}
    if len(families) < 2:
        fail("diversity_required roles resolve to one family: " + ", ".join(sorted(families)))

# --- roles declared by skills -------------------------------------------------
referenced = 0
skills_dir = root / "skills"
skill_files = sorted(skills_dir.glob("*/SKILL.md")) if skills_dir.is_dir() else []
for skill in skill_files:
    for line in skill.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^Roles:\s*(.+)$", line)
        if not match:
            continue
        names = re.findall(r"`([^`]+)`", match.group(1))
        if not names:
            fail(f"{skill.parent.name}: Roles line names no backticked role")
        for name in names:
            referenced += 1
            if name not in roles:
                fail(f"{skill.parent.name}: role {name!r} is not in models.md")

# --- human tables agree with the machine table --------------------------------
def tables() -> list[list[list[str]]]:
    found: list[list[list[str]]] = []
    current: list[str] = []
    fenced = False
    for line in lines:
        if FENCE.match(line):
            fenced = not fenced
            if current:
                found.append(current)
                current = []
            continue
        if fenced:
            continue
        if line.strip().startswith("|"):
            current.append(line)
        elif current:
            found.append(current)
            current = []
    if current:
        found.append(current)
    return [[cells(line) for line in table] for table in found]


budget: dict[str, tuple[int, str, int]] = {}
for table in tables():
    if not table:
        continue
    header = [cell.lower() for cell in table[0]]
    body = table[2:] if len(table) > 1 and all(SEPARATOR.match(cell) for cell in table[1]) else table[1:]
    if header[0] == "role":
        for row in body:
            if not row or not row[0]:
                continue
            name = row[0].strip("` ")
            if name not in roles:
                fail(f"human table names role {name!r} that is missing from the machine table")
                continue
            for index, column in enumerate(header):
                if index == 0 or index >= len(row):
                    continue
                value = row[index].strip("` ")
                if column == "family" and value and value.lower() != roles[name]["family"].lower():
                    fail(f"{name}: human table family {value!r} differs from machine table {roles[name]['family']!r}")
                if column == "effort" and value and value.lower() != roles[name]["effort"]:
                    fail(f"{name}: human table effort {value!r} differs from machine table {roles[name]['effort']!r}")
                if column == "model" and "family" not in header and value and value != roles[name]["model"]:
                    fail(f"{name}: human table model {value!r} differs from machine table {roles[name]['model']!r}")
    elif header[0] == "budget":
        indexes = {column: index for index, column in enumerate(header)}
        for row in body:
            if not row or not row[0]:
                continue
            name = row[0].lower()
            if name not in {"low", "standard", "high"}:
                continue
            try:
                size = int(row[indexes["panel size"]])
                effort = row[indexes["effort"]]
                reviewers = int(row[indexes["reviewers per axis"]])
            except (KeyError, ValueError, IndexError):
                fail(f"budget {name}: needs a numeric panel size, an effort and a numeric reviewers per axis")
                continue
            if effort not in EFFORTS:
                fail(f"budget {name}: effort {effort!r} is not low, standard or high")
            budget[name] = (size, effort, reviewers)

missing = {"low", "standard", "high"} - set(budget)
if missing:
    fail("budget table is missing: " + ", ".join(sorted(missing)))
if "standard" in budget and budget["standard"][0] != 2:
    fail("standard budget must keep the default panel size of 2")

# --- portability claim --------------------------------------------------------
dispatch = root / "docs/dispatch.md"
readme = root / "README.md"
claim_lines = [line for line in dispatch.read_text(encoding="utf-8").splitlines() if line.startswith("Portability:")] if dispatch.is_file() else []
if len(claim_lines) != 1:
    fail("docs/dispatch.md must have exactly one Portability: line")
elif readme.is_file():
    if claim_lines[0] not in readme.read_text(encoding="utf-8").splitlines():
        fail("README.md does not carry the docs/dispatch.md Portability: line exactly")
else:
    fail("missing README.md")

# --- optional live probe ------------------------------------------------------
if probe:
    command = os.environ.get("MODELS_PROBE_CMD", "").strip()
    if not command:
        print("probe: set MODELS_PROBE_CMD to a command that accepts a model id and exits 0 when it answers", file=sys.stderr)
        raise SystemExit(2)
    if errors:
        for error in errors:
            print(f"FAIL: {error}", file=sys.stderr)
        raise SystemExit(1)
    for name, row in roles.items():
        try:
            run = subprocess.run([*shlex.split(command), row["model"]], capture_output=True, text=True, timeout=PROBE_TIMEOUT)
        except (OSError, subprocess.TimeoutExpired) as error:
            fail(f"probe {name}: {error}")
            continue
        if run.returncode != 0:
            fail(f"probe {name}: {row['model']} did not answer")

if errors:
    for error in errors:
        print(f"FAIL: {error}", file=sys.stderr)
    raise SystemExit(1)

print(f"ok    models.md role table: {len(roles)} roles")
print(f"ok    skills: {referenced} role references resolve")
print("ok    fallbacks: chains resolve without cycles")
print("ok    diversity_required: " + ", ".join(sorted({roles[name]["family"] for name in diverse})))
print("ok    budget: low, standard, high")
print("ok    README portability claim matches docs/dispatch.md")
if probe:
    print("ok    probe: every model answered")
PY
