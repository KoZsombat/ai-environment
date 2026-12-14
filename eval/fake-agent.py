#!/usr/bin/env python3
"""A deterministic stand-in for an agent, used by eval/selftest.sh."""

from __future__ import annotations

import pathlib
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


if "reject a body" in prompt:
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

if "pr body" in prompt:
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
