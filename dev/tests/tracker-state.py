#!/usr/bin/env python3
"""Seed or inspect the state used by dev/tests/tracker-stub.py.

usage: tracker-state.py <operation> [args]
  label N LABEL ACTOR      add a label and a matching labeled timeline event
  clearlabels N            drop labels and timeline events
  clearcomments N          drop every comment
  comment N AUTHOR FILE    append a comment from FILE
  hashcomment N FILE       append the correct spec-hash comment for FILE
  setbody N FILE           replace the issue body
  body N                   print the issue body
  comments N               print the number of comments
  pr N URL BRANCH          record an open PR for BRANCH
  find MARKER              print issue numbers whose body contains MARKER
"""

from __future__ import annotations

import hashlib
import json
import os
import pathlib
import sys


def state_path() -> pathlib.Path:
    explicit = os.environ.get("GH_STATE")
    base = pathlib.Path(explicit) if explicit else pathlib.Path("bin/gh-state")
    return base / "issues.json"


def main(argv: list[str]) -> int:
    path = state_path()
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({"next": 1, "next_comment": 1, "issues": {}, "prs": []}, indent=2) + "\n",
            encoding="utf-8",
        )
    data = json.loads(path.read_text(encoding="utf-8"))
    if not argv:
        return 2
    op = argv[0]

    def issue(number: str) -> dict:
        return data["issues"][str(number)]

    def add_comment(number: str, author: str, body: str) -> None:
        comment_id = str(data["next_comment"])
        data["next_comment"] = int(comment_id) + 1
        issue(number).setdefault("comments", []).append(
            {"id": comment_id, "author": author, "body": body}
        )

    if op == "label":
        number, label, actor = argv[1], argv[2], argv[3]
        entry = issue(number)
        if label not in entry.setdefault("labels", []):
            entry["labels"].append(label)
        entry.setdefault("timeline", []).append(
            {"event": "labeled", "actor": actor, "label": label}
        )
    elif op == "clearlabels":
        entry = issue(argv[1])
        entry["labels"] = []
        entry["timeline"] = []
    elif op == "clearcomments":
        issue(argv[1])["comments"] = []
    elif op == "comment":
        add_comment(argv[1], argv[2], pathlib.Path(argv[3]).read_text(encoding="utf-8"))
    elif op == "hashcomment":
        body = pathlib.Path(argv[2]).read_bytes().replace(b"\r\n", b"\n")
        digest = hashlib.sha256(body).hexdigest()
        add_comment(argv[1], "alice", f"<!-- spec-hash: {digest} -->\n")
    elif op == "setbody":
        issue(argv[1])["body"] = pathlib.Path(argv[2]).read_text(encoding="utf-8")
    elif op == "body":
        sys.stdout.write(issue(argv[1]).get("body", ""))
    elif op == "comments":
        print(len(issue(argv[1]).get("comments", [])))
    elif op == "pr":
        data.setdefault("prs", []).append(
            {"number": int(argv[1]), "url": argv[2], "branch": argv[3]}
        )
    elif op == "find":
        for number, entry in sorted(data["issues"].items(), key=lambda pair: int(pair[0])):
            if argv[1] in entry.get("body", ""):
                print(number)
    else:
        return 2

    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
