#!/usr/bin/env python3
"""Surface driver adapter for the CLI fixture."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

APP = Path(__file__).with_name("cli_app.py")


def emit(payload):
    print(json.dumps(payload))


def cli(*args):
    proc = subprocess.run(
        [sys.executable, str(APP), *args],
        cwd=os.getcwd(),
        capture_output=True,
        text=True,
    )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def main():
    if len(sys.argv) < 2:
        print("usage: cli_adapter.py <verb> [args]", file=sys.stderr)
        return 2
    verb = sys.argv[1]
    if verb == "describe":
        emit(
            {
                "ok": True,
                "protocol": "surface/1",
                "surface": "cli",
                "actions": ["add"],
                "probe": {"action": "add", "args": {"text": "conformance"}},
            }
        )
        return 0
    if verb == "doctor":
        code, stdout, stderr = cli("list")
        if code == 0:
            emit({"ok": True})
        else:
            emit({"ok": False, "reason": stderr or stdout or "cli list failed"})
        return 0
    if verb == "observe":
        code, stdout, stderr = cli("list")
        if code != 0:
            emit({"ok": False, "error": stderr or stdout or "cli list failed"})
            return 0
        emit({"ok": True, "state": json.loads(stdout)})
        return 0
    if verb == "act":
        request = json.load(sys.stdin)
        action = request.get("action")
        args = request.get("args") or {}
        if action != "add":
            emit({"ok": False, "error": "unknown action: %s" % action})
            return 0
        text = args.get("text")
        if not isinstance(text, str):
            emit({"ok": False, "error": "text must be a string"})
            return 0
        code, stdout, stderr = cli("add", text)
        if code != 0:
            emit({"ok": False, "error": stderr or stdout or "cli add failed"})
            return 0
        emit({"ok": True, "result": json.loads(stdout)})
        return 0
    if verb == "evidence":
        if len(sys.argv) < 3:
            emit({"ok": False, "error": "output dir required"})
            return 0
        outdir = Path(sys.argv[2])
        outdir.mkdir(parents=True, exist_ok=True)
        code, stdout, stderr = cli("list")
        if code != 0:
            emit({"ok": False, "error": stderr or stdout or "cli list failed"})
            return 0
        body = (stdout + "\n").encode("utf-8")
        name = "cli-list.json"
        (outdir / name).write_bytes(body)
        emit(
            {
                "ok": True,
                "path": name,
                "sha256": hashlib.sha256(body).hexdigest(),
                "kind": "cli-output",
                "shows": "cli list output",
            }
        )
        return 0
    if verb == "cleanup":
        try:
            Path("cli-state.json").unlink()
        except FileNotFoundError:
            pass
        emit({"ok": True})
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
