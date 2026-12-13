#!/usr/bin/env python3
"""A traceable agent loop with allowlisted tools, budgets and schema-checked args.

Standard library only. Configure with environment variables:
  AGENT_LAB_ROOT       directory the agent may touch (default: ./notes)
  AGENT_LAB_TRACE      trace path (default: trace.jsonl)
  AGENT_LAB_VERIFY     verify command (default: none; finish reports "not run")
  MODEL_BASE_URL       OpenAI-compatible base URL (default: https://api.openai.com/v1)
  MODEL_NAME           model id
  MODEL_API_KEY        API key
"""

from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.request

ROOT = pathlib.Path(os.environ.get("AGENT_LAB_ROOT", "./notes")).resolve()
TRACE = pathlib.Path(os.environ.get("AGENT_LAB_TRACE", "trace.jsonl")).resolve()
VERIFY = os.environ.get("AGENT_LAB_VERIFY", "")
BUDGET = {"steps": 8, "tokens": 20_000, "seconds": 180}
BASE_URL = os.environ.get("MODEL_BASE_URL", "https://api.openai.com/v1").rstrip("/")
MODEL = os.environ.get("MODEL_NAME", "")
API_KEY = os.environ.get("MODEL_API_KEY", "")

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read",
            "description": "Read a UTF-8 file under the allowlisted root.",
            "parameters": {
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search",
            "description": "Search text files under the allowlisted root.",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_note",
            "description": "Write a note. The source argument is required.",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "source": {"type": "string"},
                },
                "required": ["text", "source"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "finish",
            "description": "Stop and return evidence. Runs the verify command.",
            "parameters": {
                "type": "object",
                "properties": {"evidence": {"type": "string"}},
                "required": ["evidence"],
            },
        },
    },
]

SCHEMAS = {
    "read": {"path": str},
    "search": {"query": str},
    "write_note": {"text": str, "source": str},
    "finish": {"evidence": str},
}


def checked_path(value: str) -> pathlib.Path:
    """Resolve a path and reject anything outside ROOT."""
    path = (ROOT / value).resolve()
    if path != ROOT and ROOT not in path.parents:
        raise PermissionError(f"outside allowlist: {path}")
    return path


def checked_args(name: str, args: dict) -> dict:
    """Reject missing, extra or wrongly typed arguments before dispatch."""
    if not isinstance(args, dict):
        raise ValueError("arguments must be an object")
    schema = SCHEMAS[name]
    missing = [key for key in schema if key not in args]
    extra = [key for key in args if key not in schema]
    if missing or extra:
        raise ValueError(f"bad arguments: missing={missing} extra={extra}")
    for key, kind in schema.items():
        if not isinstance(args[key], kind):
            raise ValueError(f"{key} must be {kind.__name__}")
    if name == "write_note" and not args["source"].strip():
        raise ValueError("write_note requires a non-empty source")
    return args


def read(path: str) -> str:
    target = checked_path(path)
    return target.read_text(encoding="utf-8")[:20_000]


def search(query: str) -> str:
    needle = query.lower()
    hits: list[str] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in {".md", ".txt", ".json", ".csv"}:
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for number, line in enumerate(lines, 1):
            if needle in line.lower():
                hits.append(f"{path.relative_to(ROOT)}:{number}: {line[:300]}")
                if len(hits) >= 40:
                    return "\n".join(hits)
    return "\n".join(hits) or "no matches"


def write_note(text: str, source: str) -> str:
    ROOT.mkdir(parents=True, exist_ok=True)
    index = len(list(ROOT.glob("note-*.md"))) + 1
    target = checked_path(f"note-{index:03d}.md")
    target.write_text(f"# Note\n\n{text}\n\nSource: {source}\n", encoding="utf-8")
    return str(target.relative_to(ROOT))


def finish(evidence: str) -> dict:
    result = {"evidence": evidence, "checks": "not run"}
    if VERIFY:
        completed = subprocess.run(
            VERIFY, shell=True, capture_output=True, text=True, timeout=120
        )
        result["checks"] = {
            "command": VERIFY,
            "exit": completed.returncode,
            "stdout": completed.stdout[-4_000:],
            "stderr": completed.stderr[-4_000:],
        }
    return result


def dispatch(name: str, args: dict) -> object:
    args = checked_args(name, args)
    if name == "read":
        return read(args["path"])
    if name == "search":
        return search(args["query"])
    if name == "write_note":
        return write_note(args["text"], args["source"])
    if name == "finish":
        return finish(args["evidence"])
    raise ValueError(f"unknown tool: {name}")


def call_model(messages: list[dict]) -> dict:
    if not API_KEY or not MODEL:
        raise SystemExit("set MODEL_API_KEY and MODEL_NAME")
    body = json.dumps(
        {
            "model": MODEL,
            "messages": messages,
            "tools": TOOLS,
            "tool_choice": "auto",
            "temperature": 0,
        }
    ).encode()
    request = urllib.request.Request(
        f"{BASE_URL}/chat/completions",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {API_KEY}",
        },
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        payload = json.load(response)
    message = payload["choices"][0]["message"]
    usage = payload.get("usage", {})
    return {"message": message, "tokens": usage.get("total_tokens", 0)}


def escalate(reason: str, trace: list[dict]) -> dict:
    return {"status": "escalated", "reason": reason, "trace": trace}


def run(goal: str, done_when: str) -> dict:
    system = (
        "You are a careful agent. Use the tools. Read before writing. "
        "write_note requires a real source. Stop with finish and evidence. "
        "Never claim a check you did not run."
    )
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": f"Goal: {goal}\nDone when: {done_when}"},
    ]
    trace: list[dict] = []
    spent = 0
    started = time.time()

    for step in range(1, BUDGET["steps"] + 1):
        if spent >= BUDGET["tokens"]:
            return escalate("tokens", trace)
        if time.time() - started > BUDGET["seconds"]:
            return escalate("wall clock", trace)

        reply = call_model(messages)
        spent += reply["tokens"]
        message = reply["message"]
        messages.append(message)
        calls = message.get("tool_calls") or []
        if not calls:
            return escalate("no tool call", trace)

        for call in calls:
            name = call["function"]["name"]
            args = None
            try:
                args = json.loads(call["function"]["arguments"])
                result = dispatch(name, args)
            except (ValueError, PermissionError, OSError) as error:
                result = {"error": str(error)}
            trace.append(
                {
                    "n": step,
                    "tool": name,
                    "args": args,
                    "result": result,
                    "tokens": spent,
                }
            )
            TRACE.write_text(
                "\n".join(json.dumps(item) for item in trace) + "\n", encoding="utf-8"
            )
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call["id"],
                    "content": json.dumps(result)[:20_000],
                }
            )
            if name == "finish" and isinstance(result, dict):
                return {"status": "finished", **result, "trace": trace}

    return escalate("steps", trace)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit('usage: python run.py "<goal>" "<done when>"')
    outcome = run(sys.argv[1], sys.argv[2])
    print(json.dumps(outcome, indent=2))
    raise SystemExit(0 if outcome.get("status") == "finished" else 2)
