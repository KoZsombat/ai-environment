#!/usr/bin/env python3
"""Tiny CLI surface fixture: notes in the current directory."""
import json
import sys

STATE = "cli-state.json"


def load():
    try:
        with open(STATE, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return {"notes": []}


def save(data):
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(data, fh)


def main():
    if len(sys.argv) < 2:
        print("usage: cli_app.py list | add <text>", file=sys.stderr)
        return 2
    command = sys.argv[1]
    data = load()
    if command == "list":
        print(json.dumps({"notes": data["notes"]}))
        return 0
    if command == "add":
        if len(sys.argv) < 3:
            print(json.dumps({"error": "text required"}))
            return 2
        text = sys.argv[2]
        data["notes"].append(text)
        save(data)
        print(json.dumps({"added": text}))
        return 0
    print(json.dumps({"error": "unknown command"}))
    return 2


if __name__ == "__main__":
    sys.exit(main())
