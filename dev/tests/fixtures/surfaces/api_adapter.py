#!/usr/bin/env python3
"""Surface driver adapter for the request/response API fixture."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

APP = Path(__file__).with_name("api_app.py")


def emit(payload):
    print(json.dumps(payload))


def request(method, path, body=""):
    args = [sys.executable, str(APP), method, path]
    if body:
        args.append(body)
    proc = subprocess.run(args, cwd=os.getcwd(), capture_output=True, text=True)
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def main():
    if len(sys.argv) < 2:
        print("usage: api_adapter.py <verb> [args]", file=sys.stderr)
        return 2
    verb = sys.argv[1]
    if verb == "describe":
        emit(
            {
                "ok": True,
                "protocol": "surface/1",
                "surface": "api",
                "actions": ["create-item"],
                "probe": {
                    "action": "create-item",
                    "args": {"name": "conformance"},
                },
            }
        )
        return 0
    if verb == "doctor":
        code, stdout, stderr = request("GET", "/items")
        if code == 0:
            emit({"ok": True})
        else:
            emit({"ok": False, "reason": stderr or stdout or "GET /items failed"})
        return 0
    if verb == "observe":
        code, stdout, stderr = request("GET", "/items")
        if code != 0:
            emit({"ok": False, "error": stderr or stdout or "GET /items failed"})
            return 0
        emit({"ok": True, "state": json.loads(stdout)})
        return 0
    if verb == "act":
        req = json.load(sys.stdin)
        action = req.get("action")
        args = req.get("args") or {}
        if action != "create-item":
            emit({"ok": False, "error": "unknown action: %s" % action})
            return 0
        name = args.get("name")
        if not isinstance(name, str):
            emit({"ok": False, "error": "name must be a string"})
            return 0
        code, stdout, stderr = request("POST", "/items", json.dumps({"name": name}))
        if code != 0:
            emit({"ok": False, "error": stderr or stdout or "POST /items failed"})
            return 0
        emit({"ok": True, "result": json.loads(stdout)})
        return 0
    if verb == "evidence":
        if len(sys.argv) < 3:
            emit({"ok": False, "error": "output dir required"})
            return 0
        outdir = Path(sys.argv[2])
        outdir.mkdir(parents=True, exist_ok=True)
        code, stdout, stderr = request("GET", "/items")
        if code != 0:
            emit({"ok": False, "error": stderr or stdout or "GET /items failed"})
            return 0
        body = (stdout + "\n").encode("utf-8")
        name = "api-response.json"
        (outdir / name).write_bytes(body)
        emit(
            {
                "ok": True,
                "path": name,
                "sha256": hashlib.sha256(body).hexdigest(),
                "kind": "api-response",
                "shows": "GET /items response",
            }
        )
        return 0
    if verb == "cleanup":
        try:
            Path("api-state.json").unlink()
        except FileNotFoundError:
            pass
        emit({"ok": True})
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
