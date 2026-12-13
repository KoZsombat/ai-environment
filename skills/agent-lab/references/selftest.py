#!/usr/bin/env python3
"""Prove the agent-lab loop with a deterministic mock model.

Runs loop.py against a local OpenAI-compatible server. No API key, no network.
"""

from __future__ import annotations

import importlib.util
import json
import os
import pathlib
import socket
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = pathlib.Path(__file__).resolve().parents[3]
LOOP = pathlib.Path(__file__).resolve().parent / "loop.py"
CALLS = 0


class Mock(BaseHTTPRequestHandler):
    def do_POST(self):  # noqa: N802
        global CALLS
        length = int(self.headers.get("content-length", 0))
        _ = self.rfile.read(length)
        CALLS += 1
        if CALLS == 1:
            call = ("write_note", {"text": "hello", "source": "selftest"})
        else:
            call = ("finish", {"evidence": "note written"})
        payload = {
            "choices": [
                {
                    "message": {
                        "role": "assistant",
                        "content": None,
                        "tool_calls": [
                            {
                                "id": f"call_{CALLS}",
                                "type": "function",
                                "function": {
                                    "name": call[0],
                                    "arguments": json.dumps(call[1]),
                                },
                            }
                        ],
                    }
                }
            ],
            "usage": {"total_tokens": 10},
        }
        body = json.dumps(payload).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_args):
        return


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def main() -> int:
    # A note without a source is not representable.
    spec = importlib.util.spec_from_file_location("agent_loop", LOOP)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    try:
        module.dispatch("write_note", {"text": "no source"})
    except ValueError:
        pass
    else:
        raise SystemExit("write_note accepted a missing source")

    port = free_port()
    server = ThreadingHTTPServer(("127.0.0.1", port), Mock)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            env = {
                **os.environ,
                "MODEL_BASE_URL": f"http://127.0.0.1:{port}/v1",
                "MODEL_API_KEY": "selftest",
                "MODEL_NAME": "mock",
                "AGENT_LAB_ROOT": str(root / "notes"),
                "AGENT_LAB_TRACE": str(root / "trace.jsonl"),
                "AGENT_LAB_VERIFY": "echo ok",
            }
            result = subprocess.run(
                [sys.executable, str(LOOP), "write a note", "the note has a source"],
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode != 0:
                print(result.stdout)
                print(result.stderr)
                return result.returncode
            trace = (root / "trace.jsonl").read_text(encoding="utf-8")
            notes = list((root / "notes").glob("note-*.md"))
            if not notes:
                raise SystemExit("no note written")
            text = notes[0].read_text(encoding="utf-8")
            if "Source: selftest" not in text:
                raise SystemExit("note has no source")
            if trace.count("\n") < 2:
                raise SystemExit("trace is missing steps")
            if '"status": "finished"' not in result.stdout:
                raise SystemExit("loop did not finish")
    finally:
        server.shutdown()
        thread.join(timeout=5)
    print("agent-lab selftest: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
