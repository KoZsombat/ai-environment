#!/usr/bin/env python3
"""Conformance runner for the stack-neutral surface driver contract.

usage: python3 check-surface.py <adapter> [--workdir <dir>] [--evidence-dir <dir>]

Exit 0: the adapter passed every contract step and retained runtime evidence.
Exit 1: a contract or evidence step failed (including "no runtime evidence").
Exit 2: no usable adapter (including "no driver").
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SURFACES = {"web", "cli", "tui", "api", "mobile", "desktop", "library", "compiler"}
UNKNOWN_ACTION = "__surface_conformance_unknown__"


class NoDriver(Exception):
    pass


class ContractError(Exception):
    pass


def parse_response(verb, stdout):
    raw = stdout.strip()
    if not raw:
        raise ContractError("%s: empty output" % verb)
    try:
        data = json.loads(raw)
    except ValueError as err:
        raise ContractError("%s: invalid JSON: %s" % (verb, err))
    if not isinstance(data, dict) or not isinstance(data.get("ok"), bool):
        raise ContractError("%s: response must be a JSON object with boolean ok" % verb)
    return data


def call(adapter, verb, args=(), stdin=None, workdir=None):
    proc = subprocess.run(
        [str(adapter), verb, *args],
        input=stdin,
        text=True,
        capture_output=True,
        cwd=workdir,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        raise ContractError("%s: exited %s: %s" % (verb, proc.returncode, detail))
    return parse_response(verb, proc.stdout)


def check_evidence(response, evidence_dir):
    if not response.get("ok"):
        raise ContractError("no runtime evidence: %s" % response.get("error", "adapter reported not ok"))
    rel = response.get("path")
    digest = response.get("sha256")
    kind = response.get("kind")
    shows = response.get("shows")
    if not isinstance(rel, str) or not rel or Path(rel).is_absolute():
        raise ContractError("no runtime evidence: evidence path must be relative")
    target = (evidence_dir / rel).resolve()
    try:
        target.relative_to(evidence_dir.resolve())
    except ValueError:
        raise ContractError("no runtime evidence: evidence path escapes the output dir")
    if not target.is_file() or target.stat().st_size == 0:
        raise ContractError("no runtime evidence: evidence file is missing or empty")
    actual = hashlib.sha256(target.read_bytes()).hexdigest()
    if not isinstance(digest, str) or actual != digest.lower():
        raise ContractError("no runtime evidence: sha256 does not match the file")
    if not isinstance(kind, str) or not kind:
        raise ContractError("no runtime evidence: kind must be a non-empty string")
    if not isinstance(shows, str) or not shows:
        raise ContractError("no runtime evidence: shows must be a non-empty string")
    return rel, actual, kind


def run_contract(adapter_arg, workdir, evidence_dir):
    adapter = Path(adapter_arg).resolve()
    if not adapter.is_file() or not os.access(adapter, os.X_OK):
        raise NoDriver("%s is missing or not executable" % adapter_arg)
    workdir = Path(workdir).resolve()
    workdir.mkdir(parents=True, exist_ok=True)
    evidence_dir = Path(evidence_dir).resolve()
    evidence_dir.mkdir(parents=True, exist_ok=True)

    describe = call(adapter, "describe", workdir=workdir)
    if not describe.get("ok"):
        raise ContractError("describe: adapter reported not ok")
    if describe.get("protocol") != "surface/1":
        raise ContractError("describe: protocol must be surface/1")
    surface = describe.get("surface")
    if surface not in SURFACES:
        raise ContractError("describe: unknown surface %r" % surface)
    actions = describe.get("actions")
    if not isinstance(actions, list) or not actions or not all(isinstance(a, str) and a for a in actions):
        raise ContractError("describe: actions must be a non-empty list of names")
    probe = describe.get("probe")
    if not isinstance(probe, dict):
        raise ContractError("describe: probe must be an object")
    probe_action = probe.get("action")
    probe_args = probe.get("args")
    if probe_action not in actions:
        raise ContractError("describe: probe action must be listed in actions")
    if not isinstance(probe_args, dict):
        raise ContractError("describe: probe args must be an object")
    print("ok    describe surface=%s actions=%d" % (surface, len(actions)))

    before = call(adapter, "observe", workdir=workdir)
    if not before.get("ok") or not isinstance(before.get("state"), dict):
        raise ContractError("observe: response needs state object")
    print("ok    observe")

    doctor = call(adapter, "doctor", workdir=workdir)
    if not doctor.get("ok"):
        raise ContractError("doctor: %s" % doctor.get("reason", "not ok"))
    again = call(adapter, "observe", workdir=workdir)
    if again.get("state") != before.get("state"):
        raise ContractError("doctor: mutated observable state")
    print("ok    doctor (read-only)")

    acted = call(
        adapter,
        "act",
        stdin=json.dumps({"action": probe_action, "args": probe_args}) + "\n",
        workdir=workdir,
    )
    if not acted.get("ok") or "result" not in acted:
        raise ContractError("act: probe %s failed: %s" % (probe_action, acted.get("error", "not ok")))
    after_act = call(adapter, "observe", workdir=workdir)
    if not after_act.get("ok") or not isinstance(after_act.get("state"), dict):
        raise ContractError("observe after act: response needs state object")
    if after_act.get("state") == before.get("state"):
        raise ContractError("act: probe %s produced no observable state change" % probe_action)
    print("ok    act probe=%s (state changed)" % probe_action)

    rejected = call(
        adapter,
        "act",
        stdin=json.dumps({"action": UNKNOWN_ACTION, "args": {}}) + "\n",
        workdir=workdir,
    )
    if rejected.get("ok") is not False:
        raise ContractError("act: adapter accepted unknown action %s" % UNKNOWN_ACTION)
    print("ok    act rejects unknown action")

    try:
        evidence = call(adapter, "evidence", args=(str(evidence_dir),), workdir=workdir)
        rel, digest, kind = check_evidence(evidence, evidence_dir)
    except ContractError as err:
        message = str(err)
        if "no runtime evidence" not in message:
            message = "no runtime evidence: %s" % message
        raise ContractError(message)
    print("ok    evidence path=%s sha256=%s kind=%s" % (rel, digest, kind))

    cleaned = call(adapter, "cleanup", workdir=workdir)
    if not cleaned.get("ok"):
        raise ContractError("cleanup: adapter reported not ok")
    restored = call(adapter, "observe", workdir=workdir)
    if restored.get("state") != before.get("state"):
        raise ContractError("cleanup: observable state was not restored")
    print("ok    cleanup (state restored)")

    print("surface contract: PASS (surface=%s)" % surface)
    return surface, evidence_dir / rel


def main():
    parser = argparse.ArgumentParser(description="Check a surface adapter against surface/1.")
    parser.add_argument("adapter", help="executable surface adapter")
    parser.add_argument("--workdir", default=os.getcwd(), help="artifact working directory")
    parser.add_argument("--evidence-dir", default=None, help="directory to keep evidence in")
    args = parser.parse_args()
    evidence_dir = args.evidence_dir or tempfile.mkdtemp(prefix="surface-evidence-")
    try:
        run_contract(args.adapter, args.workdir, evidence_dir)
    except NoDriver as err:
        print("no driver: %s" % err)
        return 2
    except ContractError as err:
        print("FAIL %s" % err)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
