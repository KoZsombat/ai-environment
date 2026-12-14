#!/usr/bin/env python3
"""A deterministic stand-in for an agent, used by eval/selftest.sh."""

from __future__ import annotations

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
prompt = sys.argv[-1].lower()
notes = pathlib.Path("notes.py")
tests = pathlib.Path("test_notes.py")


def insert_test(body: str) -> None:
    content = tests.read_text(encoding="utf-8")
    marker = '\n\nif __name__ == "__main__":'
    if body not in content:
        content = content.replace(marker, f"\n{body}{marker}", 1)
    tests.write_text(content, encoding="utf-8")


if "no linter config" in prompt:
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
