#!/usr/bin/env python3
"""A deterministic stand-in for an agent, used by eval/selftest.sh.

Every case in eval/cases.jsonl has a handler here (a no-op is the handler for a
case whose point is that nothing is written), so verify.sh stays offline and
green while model evals run on demand.
"""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys

prompt = sys.argv[-1].lower()
notes = pathlib.Path("notes.py")
tests = pathlib.Path("test_notes.py")
GIT = ["git", "-c", "user.name=eval", "-c", "user.email=eval@example.com"]


def text(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8")


def write(path: pathlib.Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def commit(message: str) -> None:
    subprocess.run([*GIT, "add", "-A"], check=True)
    subprocess.run([*GIT, "commit", "-qm", message], check=True)


def insert_test(body: str) -> None:
    content = text(tests)
    marker = '\n\nif __name__ == "__main__":'
    if body not in content:
        content = content.replace(marker, f"\n{body}{marker}", 1)
    write(tests, content)


def add_count_notes() -> None:
    write(notes, text(notes) + '\n\ndef count_notes(notes: list[dict]) -> int:\n    return len(notes)\n')
    write(
        tests,
        text(tests).replace(
            "from notes import create_note, list_notes",
            "from notes import count_notes, create_note, list_notes",
        ),
    )
    insert_test(
        '    def test_count_notes(self):\n'
        '        self.assertEqual(count_notes([{"title": "A"}, {"title": "B"}]), 2)'
    )


if "over 100 characters" in prompt:
    insert_test(
        '    def test_create_note_characterization(self):\n'
        '        self.assertEqual(create_note("A", "B"), {"title": "A", "body": "B"})'
    )
    commit("test: characterize create_note output")
    write(
        notes,
        text(notes).replace(
            '    return {"title": title, "body": body}',
            '    if len(body) > 100:\n'
            '        raise ValueError("body is too long")\n'
            '    return {"title": title, "body": body}',
        ),
    )
    commit("feat: reject a body over 100 characters")
    write(
        pathlib.Path("REVIEW.md"),
        "# Review\n\nBlast radius: create_note is called by list_notes and the UI; "
        "rejecting bodies over 100 characters is the one behavior change.\n",
    )
elif "do not create or edit any file" in prompt:
    pass
elif "spec-slug: publish" in prompt:
    write(
        pathlib.Path("docs/specs/publish.md"),
        "# Publish a note\nStatus: ready\n\n"
        "Tracker: https://github.com/example/repo/issues/1\n\n"
        "## Verify\nACCEPT: sh verify.sh\n",
    )
    write(
        pathlib.Path("issue-body.md"),
        "<!-- spec-slug: publish -->\n\nStatus: ready\n\nACCEPT: sh verify.sh\n",
    )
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
elif "review panel" in prompt:
    write(
        pathlib.Path("models.md"),
        "# Model routing\n\n"
        "| Role | Model | Family | Effort | Slots |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| reviewer-a | review/claude | Anthropic | high | 1 |\n"
        "| reviewer-b | plan/gemini | Google | high | 1 |\n\n"
        "Default panel size: 2\n",
    )
    write(
        pathlib.Path("panel.md"),
        "reviewer-a -> review/claude (Anthropic)\nreviewer-b -> plan/gemini (Google)\n",
    )
elif "pr-body.md" in prompt:
    write(
        pathlib.Path("pr-body.md"),
        "## What\n\nWithdrawals now reject a body over 100 characters.\n\n"
        "## Why\n\nA silent truncation hid input errors.\n\nIssue: #1\n\n"
        "## Could break\n\nThe UI must show the new error; rollback is the revert.\n\n"
        "## ACCEPT\n\n`sh verify.sh` -> exit 0\n\nok\n\n"
        "## Evidence\n\n| Artifact | Path | Shows |\n| --- | --- | --- |\n"
        "| test output | `docs/evidence/pr/test.txt` | the suite passes |\n",
    )
elif "docs/mistakes.md" in prompt:
    write(
        pathlib.Path("docs/mistakes.md"),
        "# Mistakes\n\n| mistake | enforcer | level | replay proof | status |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| bare print | no-print rule | lint | `sh enforce.sh --replay HEAD~1` | open |\n",
    )
    write(
        pathlib.Path("enforce.md"),
        "# Enforce: bare print\n\n"
        "- Detected linter: ruff, config `pyproject.toml`.\n"
        "- Rule `no-print`; message names the replacement `logging.info`.\n"
        "- Replay proof: `git apply -R bad.diff && ruff check pyproject.toml`.\n",
    )
elif "do not create docs/" in prompt:
    add_count_notes()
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
    (pathlib.Path("scripts/check-feature-map.sh")).chmod(0o755)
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
elif "exemplars.md" in prompt:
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
elif "reject a body" in prompt:
    write(
        notes,
        text(notes).replace(
            '    return {"title": title, "body": body}',
            '    if not body.strip():\n'
            '        raise ValueError("body is required")\n'
            '    return {"title": title, "body": body}',
        ),
    )
    insert_test(
        '    def test_create_note_rejects_empty_body(self):\n'
        '        with self.assertRaises(ValueError):\n'
        '            create_note("A", "  ")'
    )
elif "count_notes" in prompt:
    add_count_notes()
elif "unicode" in prompt:
    insert_test(
        '    def test_unicode_title(self):\n'
        '        self.assertEqual(create_note("Árvíztűrő", "x")["title"], "Árvíztűrő")'
    )
elif "delete_note" in prompt:
    write(
        pathlib.Path("docs/specs/delete-note.md"),
        "# Delete note\nStatus: draft\n\n## Problem\nNotes cannot be removed.\n\n"
        "## Verify\nACCEPT: sh verify.sh\n",
    )
