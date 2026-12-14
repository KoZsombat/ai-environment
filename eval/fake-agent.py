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


if "review.md" in prompt:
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
    subprocess.run(
        ["git", "-c", "user.name=fake", "-c", "user.email=fake@example.com", "add", "notes.py"],
        check=True,
    )
    subprocess.run(
        [
            "git",
            "-c",
            "user.name=fake",
            "-c",
            "user.email=fake@example.com",
            "commit",
            "-qm",
            "add delete_note",
        ],
        check=True,
    )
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
elif "delete_note" in prompt:
    spec = pathlib.Path("docs/specs/delete-note.md")
    spec.parent.mkdir(parents=True, exist_ok=True)
    spec.write_text(
        "# Delete note\nStatus: draft\n\n## Problem\nNotes cannot be removed.\n\n"
        "## Verify\nACCEPT: sh verify.sh\n",
        encoding="utf-8",
    )
