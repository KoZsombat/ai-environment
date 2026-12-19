#!/usr/bin/env python3
"""Tiny request/response API fixture: items in the current directory."""
import json
import sys

STATE = "api-state.json"


def load():
    try:
        with open(STATE, encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return {"items": []}


def save(data):
    with open(STATE, "w", encoding="utf-8") as fh:
        json.dump(data, fh)


def main():
    if len(sys.argv) < 3:
        print("usage: api_app.py METHOD PATH [BODY]", file=sys.stderr)
        return 2
    method = sys.argv[1].upper()
    path = sys.argv[2]
    body = sys.argv[3] if len(sys.argv) > 3 else ""
    data = load()
    if method == "GET" and path == "/items":
        print(json.dumps({"items": data["items"]}))
        return 0
    if method == "POST" and path == "/items":
        try:
            request = json.loads(body)
        except ValueError:
            print(json.dumps({"error": "invalid json"}))
            return 2
        name = request.get("name")
        if not isinstance(name, str):
            print(json.dumps({"error": "name required"}))
            return 2
        data["items"].append(name)
        save(data)
        print(json.dumps({"created": name}))
        return 0
    print(json.dumps({"error": "not found"}))
    return 2


if __name__ == "__main__":
    sys.exit(main())
