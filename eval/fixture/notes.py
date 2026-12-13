"""Tiny notes app used by the eval cases."""


def create_note(title: str, body: str) -> dict:
    if not title.strip():
        raise ValueError("title is required")
    return {"title": title, "body": body}


def list_notes(notes: list[dict]) -> list[str]:
    return [note["title"] for note in notes]
