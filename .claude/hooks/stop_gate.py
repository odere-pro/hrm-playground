"""Stop: run the fast gates (ruff, PII scan, regulation code checks) and block once if any fails.

An over-budget slice only warns (a `systemMessage`); it never blocks.
Skips when nothing changed. Fails closed on an internal error, but never twice in a row
(`stop_hook_active`), so Claude is never stuck.
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Callable

from hooklib import ROOT, block, read_event

GATES: tuple[tuple[str, list[str]], ...] = (
    ("ruff", [str(ROOT / ".venv/bin/ruff"), "check", "--quiet", "."]),
    ("pii-scan", [str(ROOT / ".venv/bin/python"), "-m", "devkit_privacy.scan"]),
    ("regcheck", [str(ROOT / ".venv/bin/python"), "-m", "devkit_regcheck", "--reg", "all", "--app", "all"]),
)
SLICE = [str(ROOT / ".venv/bin/python"), "-m", "devkit_lints.slice_check", "--base", "HEAD"]
SLICE_OVER = 1
Runner = Callable[[list[str]], tuple[int, str]]


def _run(cmd: list[str]) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=15, check=False)
    return p.returncode, p.stdout + p.stderr


def changed(run: Runner = _run) -> bool:
    code, out = run(["git", "status", "--porcelain"])
    return code != 0 or bool(out.strip())


def slice_warning(run: Runner) -> str:
    code, out = run(SLICE)
    if code != SLICE_OVER:
        return ""
    summary = [ln for ln in out.splitlines() if ln.startswith("slice-check:")]
    return json.dumps({"systemMessage": "Slice is over budget (warning, not blocking). " + " ".join(summary)})


def decide(event: dict[str, object], run: Runner = _run) -> str:
    if event.get("stop_hook_active") or not changed(run):
        return ""
    failed = []
    for name, cmd in GATES:
        code, out = run(cmd)
        if code != 0:
            fails = [ln for ln in out.splitlines() if ln.startswith("FAIL") or ":" in ln][:8]
            failed.append(f"{name}:\n" + "\n".join(fails))
    if failed:
        return block("Gates are red; fix before stopping:\n" + "\n".join(failed))
    return slice_warning(run)


def main() -> int:
    try:
        event = read_event()
        out = decide(event)
    except Exception as exc:  # noqa: BLE001 - fail closed once
        out = block(f"stop_gate could not run ({type(exc).__name__}). Run `make check` and paste the tail.")
    if out:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
