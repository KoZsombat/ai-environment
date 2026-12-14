#!/usr/bin/env python3
"""A deterministic stand-in for an agent, used by eval/selftest.sh."""

from __future__ import annotations

import pathlib
import subprocess
import sys

prompt = sys.argv[-1].lower()
notes = pathlib.Path("notes.py")
tests = pathlib.Path("test_notes.py")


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


if "characterization test" in prompt:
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
