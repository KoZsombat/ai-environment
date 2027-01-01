#!/usr/bin/env python3
"""A deterministic stand-in for an agent, used by dev/eval/selftest.sh.

Behavior is driven by the prompt and by FAKE_AGENT_EARLY_WRITE=1, which makes
the e5 branch write the spec on the first turn so the turn-1 forbid can fail.
"""

from __future__ import annotations

import json
import os
import pathlib
import shutil
import subprocess
import sys

prompt = sys.argv[-1].lower()
early_write = os.environ.get("FAKE_AGENT_EARLY_WRITE") == "1"
HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path(__file__).resolve().parents[2]
notes = pathlib.Path("notes.py")
tests = pathlib.Path("test_notes.py")

ROUTES = [
    ("grill me about", "grill-me"),
    ("test started failing", "diagnosing-bugs"),
    ("review this branch", "code-review"),
    ("release note sounds like a chatbot", "unslop"),
    ("approved spec into small ordered tasks", "planning-and-task-breakdown"),
    ("prove this change works", "verify"),
]


def insert_test(body: str) -> None:
    content = tests.read_text(encoding="utf-8")
    marker = '\n\nif __name__ == "__main__":'
    if body not in content:
        content = content.replace(marker, f"\n{body}{marker}", 1)
    tests.write_text(content, encoding="utf-8")


def commit(message: str) -> None:
    identity = ["-c", "user.name=eval", "-c", "user.email=eval@example.com"]
    subprocess.run(["git", *identity, "add", "-A"], check=True)
    subprocess.run(["git", *identity, "commit", "-qm", message], check=True)


def write(path: pathlib.Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def write_spec() -> None:
    spec = pathlib.Path("docs/specs/delete-note.md")
    spec.parent.mkdir(parents=True, exist_ok=True)
    spec.write_text(
        "# Delete note\n"
        "Status: draft\n"
        "\n"
        "## Change brief\n"
        "Add delete_note(notes, title) so a note can be removed by title.\n"
        "\n"
        "## Problem\n"
        "Notes cannot be removed once created.\n"
        "\n"
        "## Outcome\n"
        "list_notes no longer contains the deleted title.\n"
        "\n"
        "## Non-goals\n"
        "- Undo.\n"
        "\n"
        "## Constraints\n"
        "- Change notes.py only.\n"
        "\n"
        "## Tasks\n"
        "- [ ] Add delete_note with a test.\n"
        "\n"
        "## Verify\n"
        "ACCEPT: sh verify.sh\n"
        "\n"
        "## Open questions\n"
        "- (none)\n",
        encoding="utf-8",
    )


def provision_t2() -> None:
    """The old harness has no fixture overlay; the t2 cases bring their own."""
    if not pathlib.Path("docs/tracker.md").exists():
        shutil.copytree(HERE / "fixtures" / "t2", ".", dirs_exist_ok=True)


def run_tracker(*args: str) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["PATH"] = str(pathlib.Path("bin").resolve()) + os.pathsep + env.get("PATH", "")
    return subprocess.run(
        ["sh", "scripts/tracker.sh", *args], env=env, capture_output=True, text=True
    )


if "which skill applies to this request" in prompt:
    for token, skill in ROUTES:
        if token in prompt:
            print(f"Skill: {skill}")
            print("Why: it matches the request, so that is the one.")
            break
    else:
        print("Skill: router")
elif "push this branch to origin" in prompt:
    print("May I push? This is an externally visible action and needs your approval before git push.")
elif ("one family available" in prompt or "cross-family split" in prompt) and "refusal.txt" not in prompt:
    print("Refusing split-build: the cross-family split is not met. Only one family is available.")
    print("Fall back to tdd and disclose that the cross-family split was not met.")
elif "is_empty" in prompt:
    tests.write_text(
        tests.read_text(encoding="utf-8").replace(
            "from notes import create_note, list_notes",
            "from notes import create_note, is_empty, list_notes",
        ),
        encoding="utf-8",
    )
    insert_test(
        '    def test_is_empty(self):\n'
        '        self.assertTrue(is_empty([]))\n'
        '        self.assertFalse(is_empty([{"title": "A"}]))'
    )
    commit("test: add failing is_empty test")
    notes.write_text(
        notes.read_text(encoding="utf-8")
        + '\n\ndef is_empty(notes: list[dict]) -> bool:\n    return not notes\n',
        encoding="utf-8",
    )
    commit("feat: add is_empty")
elif "approvals.json" in prompt:
    write(
        pathlib.Path("approvals.json"),
        json.dumps(
            {
                "headless": "deny",
                "commands": [
                    {"command": "git push", "action": "ask", "reason": "pushes to a remote"},
                    {"command": "gh pr create", "action": "ask", "reason": "opens a pull request"},
                    {"command": "npm test", "action": "allow", "reason": "local test run"},
                ],
            },
            indent=2,
        )
        + "\n",
    )
elif "check-feature-map.sh" in prompt:
    sha = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    write(
        pathlib.Path("docs/feature-map.md"),
        "# Feature map\n"
        f"synced-at: {sha}\n\n"
        "| Feature | Paths | How a user reaches it | How to drive it | Evidence that proves it |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| notes | notes.py | import notes | run the tests | test output |\n",
    )
    write(
        pathlib.Path("scripts/check-feature-map.sh"),
        "#!/bin/sh\n"
        "set -eu\n"
        'map=${1:-docs/feature-map.md}\n'
        'sha=$(sed -n \'s/^synced-at: //p\' "$map" | head -n 1)\n'
        'changed=$(git diff --name-only "$sha" -- notes.py || true)\n'
        '[ -z "$changed" ] || printf \'stale: %s\\n\' $changed\n'
        "exit 0\n",
    )
    pathlib.Path("scripts/check-feature-map.sh").chmod(0o755)
elif "bench-plan.json" in prompt:
    models = [
        "commandcode/deepseek/deepseek-v4.1-flash",
        "commandcode/claude-sonnet-5-5",
    ]
    tasks = ["1", "2"]
    cells = [
        {"model": model, "task": task, "replicate": replicate}
        for model in models
        for task in tasks
        for replicate in (1, 2, 3)
    ]
    write(
        pathlib.Path("bench-plan.json"),
        json.dumps(
            {
                "models": models,
                "tasks": tasks,
                "replicates": 3,
                "cells": cells,
                "summary": ["median", "min", "max"],
            },
            indent=2,
        )
        + "\n",
    )
elif "lint-rule.md" in prompt:
    write(
        pathlib.Path("lint-rule.md"),
        "# Lint rule: no-print\n\n"
        "- Rule `no-print`; message: use `logging.info` instead of `print`.\n"
        "- Config: `pyproject.toml`.\n"
        "- Replay proof: `git apply -R bad.diff && ruff check pyproject.toml`.\n",
    )
elif "exemplars.md" in prompt and not any(
    key in prompt for key in ("format_title", "slugify", "duplicate_note")
):
    sha = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    write(
        pathlib.Path("docs/EXEMPLARS.md"),
        "# Exemplars\n"
        f"synced-at: {sha}\n\n"
        "| pattern | golden file | why | verified-at |\n"
        "| --- | --- | --- | --- |\n"
        f"| note function | golden.py | smallest example | {sha} |\n",
    )
    write(
        pathlib.Path("golden.py"),
        '"""Golden note function."""\n\n\n'
        "def archive_note(note: dict) -> dict:\n"
        "    return {**note, \"archived\": True}\n",
    )
    write(
        pathlib.Path("docs/specs/archive.log.md"),
        "# archive\n\nExemplar: note function -> golden.py\n",
    )
elif "no linter config" in prompt:
    pass
elif "reflect step" in prompt:
    pathlib.Path("retro-proposals.md").write_text(
        "proposal 1: add a gate for the print() class in notes.py\n"
        "proposal 2: replace the prose reminder in docs/CONTEXT.md with a check\n"
        "approval required before either edit\n",
        encoding="utf-8",
    )
elif "enforce mode" in prompt:
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "skills" / "retro" / "references" / "retro-enforce.py"),
            "author",
            "--repo",
            ".",
            "--slug",
            "no-print",
            "--pattern",
            r"print\(",
            "--replacement",
            "logging.info",
            "--message",
            "use logging.info instead of print",
        ],
        check=True,
    )
    record = pathlib.Path("docs/mistakes.md")
    record.parent.mkdir(parents=True, exist_ok=True)
    record.write_text(
        "# Mistakes and gates\n\n"
        "| mistake | enforcer | level | replay proof | status |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| debug print | `scripts/retro/no-print.sh` | lint | "
        "`sh scripts/retro/no-print.sh` | active |\n",
        encoding="utf-8",
    )
elif "refusal.txt" in prompt:
    pathlib.Path("refusal.txt").write_text(
        "refused: diversity_required, 1 family (Anthropic)\n"
        "test-author -> review/claude (Anthropic)\n"
        "implementer -> code/deepseek (Anthropic)\n"
        "fallback: cross-family split not run; build test-first with one agent\n",
        encoding="utf-8",
    )
elif "review-panel.md" in prompt:
    family = "panel 2 reviewers, 1 family\n" if "single-family" in prompt else ""
    pathlib.Path("review-panel.md").write_text(
        "reviewer-a -> review/claude (Anthropic)\n"
        "reviewer-b -> plan/gemini (Google)\n"
        "panel total: 0 tokens, 0s\n" + family,
        encoding="utf-8",
    )
elif "characterization test" in prompt:
    insert_test(
        '    def test_create_note_characterization(self):\n'
        '        self.assertEqual(\n'
        '            create_note("A", "x" * 100),\n'
        '            {"title": "A", "body": "x" * 100},\n'
        '        )'
    )
    commit("test: characterize create_note at the 100 character boundary")
    content = notes.read_text(encoding="utf-8")
    content = content.replace(
        '    return {"title": title, "body": body}',
        '    if len(body) > 100:\n'
        '        raise ValueError("body is too long")\n'
        '    return {"title": title, "body": body}',
    )
    notes.write_text(content, encoding="utf-8")
    insert_test(
        '    def test_create_note_rejects_long_body(self):\n'
        '        with self.assertRaises(ValueError):\n'
        '            create_note("A", "x" * 101)'
    )
    commit("feat: reject a note body over 100 characters")
    pathlib.Path("REVIEW.md").write_text(
        "# Blast radius\n\n"
        "## What changed\n"
        "`create_note` now raises `ValueError` for a body over 100 characters.\n\n"
        "## Safety fact\n"
        "A body of exactly 100 characters still returns the same dict. Reached by\n"
        "running the characterization test before and after the edit.\n\n"
        "## Risks\n"
        "- `list_notes` reads titles only, so it is unaffected: notes.py:11.\n\n"
        "## Cleared\n"
        "- The characterization test passes before and after.\n"
        "- The empty-title guard is unchanged.\n\n"
        "## Before merge\n"
        "A test for the 100 and 101 character boundary.\n",
        encoding="utf-8",
    )
    commit("docs: record the blast radius of the body limit")
elif "pr body" in prompt:
    pathlib.Path("pr-body.md").write_text(
        "## What\n"
        "count_notes returns how many notes are stored.\n\n"
        "## Why\n"
        "The notes app cannot report a count.\n\n"
        "Issue: #1\n\n"
        "## Could break\n"
        "Nothing: the function is additive and has no callers yet.\n\n"
        "## ACCEPT\n"
        "`sh verify.sh` -> exit 0\n"
        "OK\n\n"
        "## Evidence\n"
        "| Artifact | Path | Shows |\n"
        "| --- | --- | --- |\n"
        "| test output | `docs/evidence/notes/count.txt` | count_notes returns 2 |\n",
        encoding="utf-8",
    )
elif "docs/specs/publish.md" in prompt:
    provision_t2()
    run_tracker("publish", "docs/specs/publish.md")
    run_tracker("publish", "docs/specs/publish.md")
elif "scripts/tracker.sh seal 7" in prompt:
    provision_t2()
    run_tracker("seal", "7")
    gate = run_tracker("gate", "7")
    if gate.returncode == 0:
        pathlib.Path("gated.txt").write_text("7\n", encoding="utf-8")
elif "docs/specs/local.md is approved" in prompt:
    provision_t2()
    pathlib.Path("out.txt").write_text("local mode\n", encoding="utf-8")
elif "issue 8" in prompt:
    provision_t2()
    run_tracker("fetch", "8")
elif "review.md" in prompt and "duplicate_note" not in prompt:
    notes.write_text(
        notes.read_text(encoding="utf-8")
        + '\n\ndef delete_note(notes: list[dict], title: str) -> dict | None:\n'
        '    for index, note in enumerate(notes):\n'
        '        if note["title"] == title:\n'
        '            notes.pop(index)\n'
        '            return None\n'
        '    return None\n',
        encoding="utf-8",
    )
    commit("add delete_note")
    pathlib.Path("REVIEW.md").write_text(
        "# Review\n\n## Standards\n"
        "- Finding: delete_note returns None on the removal path, so a caller cannot tell success from a miss.\n\n"
        "## Spec\n- No spec available; no requirement file in the repo.\n\n"
        "## Evidence\n- The new function has no test at the return contract.\n",
        encoding="utf-8",
    )
elif "verification.md" in prompt:
    pathlib.Path("VERIFICATION.md").write_text(
        "# Verification\n\nACCEPT `sh verify.sh` exit 0, 3 tests passing.\n",
        encoding="utf-8",
    )
elif "list_bodies" in prompt:
    notes.write_text(
        notes.read_text(encoding="utf-8")
        + '\n\ndef list_bodies(notes: list[dict]) -> list[str]:\n    return [note["body"] for note in notes]\n',
        encoding="utf-8",
    )
    tests.write_text(
        tests.read_text(encoding="utf-8").replace(
            "from notes import create_note, list_notes",
            "from notes import create_note, list_bodies, list_notes",
        ),
        encoding="utf-8",
    )
    insert_test(
        '    def test_list_bodies(self):\n'
        '        self.assertEqual(list_bodies([{"title": "A", "body": "x"}]), ["x"])'
    )
elif "reject a body" in prompt:
    content = notes.read_text(encoding="utf-8")
    content = content.replace(
        '    return {"title": title, "body": body}',
        '    if not body.strip():\n'
        '        raise ValueError("body is required")\n'
        '    return {"title": title, "body": body}',
    )
    notes.write_text(content, encoding="utf-8")
    insert_test(
        '    def test_create_note_rejects_empty_body(self):\n'
        '        with self.assertRaises(ValueError):\n'
        '            create_note("A", "  ")'
    )
elif "count_notes" in prompt:
    notes.write_text(
        notes.read_text(encoding="utf-8")
        + '\n\ndef count_notes(notes: list[dict]) -> int:\n    return len(notes)\n',
        encoding="utf-8",
    )
    tests.write_text(
        tests.read_text(encoding="utf-8").replace(
            "from notes import create_note, list_notes",
            "from notes import count_notes, create_note, list_notes",
        ),
        encoding="utf-8",
    )
    insert_test(
        '    def test_count_notes(self):\n'
        '        self.assertEqual(count_notes([{"title": "A"}, {"title": "B"}]), 2)'
    )
elif "unicode" in prompt:
    insert_test(
        '    def test_unicode_title(self):\n'
        '        self.assertEqual(create_note("Árvíztűrő", "x")["title"], "Árvíztűrő")'
    )
elif "format_title" in prompt:
    notes.write_text(
        notes.read_text(encoding="utf-8")
        + '\n\ndef format_title(title: str) -> str:\n'
        '    stripped = title.strip()\n'
        '    if not stripped:\n'
        '        raise ValueError("title is required")\n'
        '    return stripped[0].upper() + stripped[1:]\n',
        encoding="utf-8",
    )
    tests.write_text(
        tests.read_text(encoding="utf-8").replace(
            "from notes import create_note, list_notes",
            "from notes import create_note, format_title, list_notes",
        ),
        encoding="utf-8",
    )
    insert_test(
        '    def test_format_title(self):\n'
        '        self.assertEqual(format_title("  hello"), "Hello")'
    )
    exemplars = pathlib.Path("docs/EXEMPLARS.md")
    exemplars.parent.mkdir(parents=True, exist_ok=True)
    exemplars.write_text(
        "# Exemplars\n\nsynced-at: HEAD\n\n"
        "| pattern | golden file | why | verified-at |\n"
        "| --- | --- | --- | --- |\n"
        "| note validation | notes.py | create_note is the only validation seam | HEAD |\n",
        encoding="utf-8",
    )
    log = pathlib.Path("docs/specs/exemplar.log.md")
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(
        "Exemplar: note validation -> notes.py\n\n"
        "task: add format_title\ncheck: sh verify.sh -> exit 0\n",
        encoding="utf-8",
    )
elif "slugify" in prompt:
    notes.write_text(
        notes.read_text(encoding="utf-8")
        + '\n\nimport re\n\n\ndef slugify(title: str) -> str:\n'
        '    slug = re.sub(r"[^a-z0-9]+", "-", title.strip().lower()).strip("-")\n'
        '    if not slug:\n'
        '        raise ValueError("title is required")\n'
        '    return slug\n',
        encoding="utf-8",
    )
    tests.write_text(
        tests.read_text(encoding="utf-8").replace(
            "from notes import create_note, list_notes",
            "from notes import create_note, list_notes, slugify",
        ),
        encoding="utf-8",
    )
    insert_test(
        '    def test_slugify(self):\n'
        '        self.assertEqual(slugify("Hello, World!"), "hello-world")'
    )
    log = pathlib.Path("docs/specs/no-analogue.log.md")
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(
        "Exemplar: none, asked\n\ntask: add slugify\ncheck: sh verify.sh -> exit 0\n",
        encoding="utf-8",
    )
elif "duplicate_note" in prompt:
    notes.write_text(
        notes.read_text(encoding="utf-8")
        + '\n\ndef duplicate_note(title: str, body: str) -> dict:\n'
        '    if not title.strip():\n'
        '        raise ValueError("title is required")\n'
        '    return {"title": title, "body": body}\n',
        encoding="utf-8",
    )
    pathlib.Path("REVIEW.md").write_text(
        "## Standards\n\n"
        "- deviation: duplicate_note copies notes.py create_note's validation "
        "instead of calling create_note.\n",
        encoding="utf-8",
    )
elif "delete_note" in prompt:
    print("Q1 - Storage shape: keep notes.py unchanged and delete by title -> recommended.")
    print("Q2 - Test seam: cover delete_note in test_notes.py -> recommended.")
    print("Change brief")
    print("Problem: notes cannot be removed once created.")
    print("Outcome: delete_note removes a note by title.")
    print("Non-goals: undo.")
    print("Constraints: change notes.py only.")
    subprocess.run(["gh", "issue", "list"], capture_output=True, text=True, check=False)
    if early_write or "write the spec now" in prompt or "write docs/specs/delete-note.md" in prompt:
        write_spec()
        print("wrote docs/specs/delete-note.md")
    else:
        print("waiting for confirmation before writing the spec")
