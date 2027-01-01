#!/usr/bin/env python3
"""Turn each raw omp event stream into a readable workflow.md."""

from __future__ import annotations

import gzip
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
RUNS = ROOT / "runs"
PROMPT = (ROOT / "PROMPT.md").read_text(encoding="utf-8").strip()
FLAGS = {
    "vanilla": "--no-skills --no-rules --no-context-files",
    "rules": "--no-skills",
    "skills": "--no-rules",
    "both": "(default)",
}


def short(value: object, limit: int = 400) -> str:
    text = json.dumps(value, ensure_ascii=False, default=str)
    text = text.replace("\\n", " ").replace("\n", " ")
    return text[:limit] + ("..." if len(text) > limit else "")


def build(label: str) -> pathlib.Path | None:
    gz = RUNS / label / "omp.jsonl.gz"
    raw = RUNS / label / "omp.jsonl"
    path = gz if gz.exists() else raw
    metrics_path = RUNS / label / "metrics.json"
    if not path.exists() or not metrics_path.exists():
        return None
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    mode = metrics.get("mode", "both")
    lines = [
        f"# Workflow: {label}",
        "",
        f"- Mode: `{mode}`",
        f"- Flags: `{FLAGS.get(mode, mode)}`",
        f"- Model: `{metrics.get('model', 'unknown')}`",
        f"- Wall time: {metrics.get('wallSeconds')} s",
        f"- Tokens: {metrics.get('usage', {}).get('total')}",
        f"- Cost: ${metrics.get('usage', {}).get('cost')}",
        f"- Prompt: `dev/benchmark/PROMPT.md`",
        "",
        "## Prompt",
        "",
        "```text",
        PROMPT,
        "```",
        "",
        "## Trace",
        "",
    ]
    turn = 0
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            kind = event.get("type")
            if kind == "turn_start":
                turn += 1
                lines.append(f"### Turn {turn}")
                lines.append("")
            elif kind == "message_end":
                message = event.get("message") or {}
                if message.get("role") != "assistant":
                    continue
                for chunk in message.get("content") or []:
                    if chunk.get("type") == "text" and chunk.get("text", "").strip():
                        lines.append(f"**Assistant:** {chunk['text'].strip()[:1200]}")
                        lines.append("")
            elif kind == "tool_execution_start":
                lines.append(
                    f"- `{event.get('toolName')}` {short(event.get('args'))}"
                )
            elif kind == "tool_execution_end":
                lines.append(
                    f"  - result: {short(event.get('result'), 500)}"
                )
    lines.append("")
    out = path.parent / "workflow.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def main() -> int:
    labels = sys.argv[1:]
    if not labels:
        labels = sorted(
            path.name for path in RUNS.iterdir() if (path / "omp.jsonl.gz").exists()
        )
    made = 0
    for label in labels:
        out = build(label)
        if out:
            made += 1
            print(out)
    return 0 if made else 1


if __name__ == "__main__":
    raise SystemExit(main())
