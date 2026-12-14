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
    spec = pathlib.Path("docs/specs/delete-note.md")
    spec.parent.mkdir(parents=True, exist_ok=True)
    spec.write_text(
        "# Delete note\nStatus: draft\n\n## Problem\nNotes cannot be removed.\n\n"
        "## Verify\nACCEPT: sh verify.sh\n",
        encoding="utf-8",
    )
