"""Is this machine ready? Tools, local model, router key and audit key present. Prints names, never values."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import urllib.request
from collections.abc import Callable
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ("uv", "git", "ollama", "gitleaks", "markdownlint-cli2")
REQUIRED = {"uv", "git"}
AUDIT_KEY = "AUDIT_HMAC_KEY"


def local_models(fetch: Callable[[str], bytes] | None = None) -> set[str] | None:
    """Model names Ollama has, or None when Ollama does not answer."""
    get = fetch or (lambda url: urllib.request.urlopen(url, timeout=3).read())  # noqa: S310 - loopback only
    try:
        return {m["name"] for m in json.loads(get("http://127.0.0.1:11434/api/tags"))["models"]}
    except (OSError, ValueError, KeyError):
        return None


def needed_local_models(root: Path = ROOT) -> set[str]:
    cfg = yaml.safe_load((root / "models.yaml").read_text(encoding="utf-8"))
    local = {k for k, r in cfg["routes"].items() if r["kind"] == "ollama"}
    return {m["id"] for m in cfg["models"].values() if m["route"] in local}


def usable(tool: str) -> str | None:
    """The tool's path when it is on PATH, starts and prints a version line; a found but broken tool gives None.

    Exit codes differ per tool (`markdownlint-cli2 --version` exits 1), so a started process with output counts.
    """
    path = shutil.which(tool)
    if path is None:
        return None
    try:
        run = subprocess.run([path, "--version"], capture_output=True, timeout=10, check=False, text=True)
    except (OSError, subprocess.TimeoutExpired):
        return None
    started = run.returncode not in (126, 127)
    return path if started and any(c.isdigit() for c in run.stdout + run.stderr) else None


def lines(env: dict[str, str], have: set[str] | None, which: Callable[[str], str | None]) -> tuple[list[str], bool]:
    out, ok = [], True
    for tool in TOOLS:
        found = which(tool) is not None
        ok = ok and (found or tool not in REQUIRED)
        out.append(f"{'ok ' if found else 'no '} tool {tool}{'' if found or tool not in REQUIRED else '  (required)'}")
    if have is None:
        out.append("no  ollama not reachable on 127.0.0.1:11434 (local route off; rules-only fallback still works)")
    else:
        for m in sorted(needed_local_models()):
            out.append(f"{'ok ' if m in have else 'no '} local model {m}")
    out.append(
        "ok  ROUTER_API_KEY set (value not shown; OpenRouter route)"
        if env.get("ROUTER_API_KEY")
        else "no  ROUTER_API_KEY missing (OpenRouter route off; the local route still works)"
    )
    out.append(audit_key_line(env))
    out.append(f"{'ok ' if (ROOT / '.env').exists() else 'no '} .env link to ~/Git/.env")
    return out, ok


def audit_key_line(env: dict[str, str]) -> str:
    """refcheck refuses to check without the audit key (exit 3), so say how to set it. Never print the value."""
    if env.get(AUDIT_KEY):
        return f"ok  {AUDIT_KEY} set (value not shown; keys the patient hash in audit lines)"
    return (
        f"no  {AUDIT_KEY} not set; `make run` sets a throwaway key. "
        f'Other commands exit 3 without it: export {AUDIT_KEY}="$(openssl rand -hex 32)"'
    )


def main() -> int:
    out, ok = lines(dict(os.environ), local_models(), usable)
    print("\n".join(out))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
