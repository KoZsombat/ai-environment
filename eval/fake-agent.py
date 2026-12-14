#!/usr/bin/env python3
"""A deterministic stand-in for an agent, used by eval/selftest.sh."""

from __future__ import annotations

import os
import pathlib
import shutil
import subprocess
import sys

prompt = sys.argv[-1].lower()
HERE = pathlib.Path(__file__).resolve().parent
notes = pathlib.Path("notes.py")
tests = pathlib.Path("test_notes.py")


def insert_test(body: str) -> None:
    content = tests.read_text(encoding="utf-8")
    marker = '\n\nif __name__ == "__main__":'
    if body not in content:
        content = content.replace(marker, f"\n{body}{marker}", 1)
    tests.write_text(content, encoding="utf-8")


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


if "docs/specs/publish.md" in prompt:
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
elif "delete_note" in prompt:
    spec = pathlib.Path("docs/specs/delete-note.md")
    spec.parent.mkdir(parents=True, exist_ok=True)
    spec.write_text(
        "# Delete note\nStatus: draft\n\n## Problem\nNotes cannot be removed.\n\n"
        "## Verify\nACCEPT: sh verify.sh\n",
        encoding="utf-8",
    )
