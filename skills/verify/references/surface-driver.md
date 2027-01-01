# Surface driver contract (`surface/1`)

One stack-neutral boundary between `verify` and any running artifact. A **surface adapter** is an executable that maps a real artifact's runtime to this protocol. Web, CLI/TUI, API, mobile, desktop and library/compiler adapters all implement the same verbs; stack details live in the adapter, never in a skill rule.

## Invocation

```text
<adapter> <verb> [args]
```

- stdin carries one JSON object for `act`; stdout carries one JSON object (whitespace allowed, no extra output).
- Every response has boolean `ok`. Domain refusals return `{"ok": false, "error": "..."}` with exit 0; invalid invocation or transport exits non-zero.
- stderr is diagnostics only and never part of the contract.
- The adapter runs in the artifact's working directory and must be safe to run twice: `doctor` and `observe` do not mutate state; `probe` makes a real, observable state change; `cleanup` removes only what the adapter started and restores the state observed before the probe.

## Required verbs

| Verb | Request | Response |
| --- | --- | --- |
| `describe` | none | `ok`, `protocol: "surface/1"`, `surface` (`web`, `cli`, `tui`, `api`, `mobile`, `desktop`, `library`, `compiler`), non-empty `actions` list, `probe: {"action": "<listed action>", "args": {...}}` |
| `doctor` | none | `ok`; when false, `reason` says why the artifact is not drivable |
| `observe` | none | `ok`, `state` JSON object read from the artifact |
| `act` | `{"action": "...", "args": {...}}` | `ok`, `result`; an unknown action returns `ok: false` with `error` |
| `evidence` | one positional output directory | `ok`, relative `path` inside that directory, lowercase hex `sha256` of the file bytes, non-empty `kind` and `shows`; the file is non-empty |
| `cleanup` | none | `ok` |

`probe` names a safe, reversible action the adapter runs in a disposable working directory: `observe` before and after must show its effect, and `cleanup` must restore the initial observed state. A no-op probe fails conformance.

## Evidence and refusal

The evidence file is the runtime proof a verification report links. Evidence must stay inside the given directory; an absolute path, a path escape, an empty file or a hash mismatch fails the contract.

Run the conformance fixture before trusting an adapter:

```text
python3 references/check-surface.py <adapter> [--workdir <dir>] [--evidence-dir <dir>]
```

- Exit 0: the adapter passed and the evidence path is printed.
- Exit 2 with `no driver`: no usable adapter exists. `verify` reports `no driver` on the runtime row and refuses to mark the change done; propose the cheapest adapter to add instead of skipping silently.
- Exit 1 with `no runtime evidence` or another failure: the claim is refused until the artifact is driven and evidence is captured.
- Before reporting done, confirm the retained files with `sh references/check-evidence.sh <evidence...>`; it exits non-zero with `no runtime evidence` when no non-empty artifact is present.

The source repo's fixtures under `dev/tests/fixtures/surfaces/` show a CLI adapter and a request/response API adapter passing the same conformance check. Never assume a browser or a single surface; a missing adapter reports `no driver` instead of passing silently.

## Configured PR preview

When the project plan names a preview command or URL and a CI preview job, run the same adapter and conformance fixture against the running PR preview on the latest head. The adapter stays stack-specific while the skill rules stay host-neutral: no provider-specific adapter or stack rule. Capture screenshots and logs against the preview URL into the evidence directory (typically `docs/evidence/<slug>/`), and report the preview evidence row with that path. When the plan records `none`, report that no preview was configured and never claim a preview check.
