"""Shared edge for the local hooks: read the event, answer in Claude Code's JSON shapes.

The stop gate fails closed (vault: security/Guardrails in Claude Code): an internal error blocks
with one reason, instead of letting the stop through.
"""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import tomllib
from collections.abc import Iterable
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]


def read_event(stream: Any = None) -> dict[str, Any]:
    raw = (stream or sys.stdin).read()
    data = json.loads(raw) if raw.strip() else {}
    if not isinstance(data, dict):
        raise ValueError("event is not a JSON object")
    return data


def block(reason: str) -> str:
    return json.dumps({"decision": "block", "reason": reason})


URL = re.compile(r"https?://[^\s\"'<>)\]]+")


BARE_HOST = re.compile(
    r"(?<![\w./@:%-])((?:[a-z0-9][a-z0-9-]*\.)+[a-z]{2,}|\d{1,3}(?:\.\d{1,3}){3})(?=:\d+(?:[/\s\"']|$)|/)",
    re.IGNORECASE,
)


def load_config(root: Path = ROOT) -> dict[str, Any]:
    with (root / "regkit.toml").open("rb") as handle:
        section: dict[str, Any] = tomllib.load(handle)["regcheck"]
    return section


def off_allowlist(text: str, allowed: Iterable[str]) -> bool:
    permitted = set(allowed)
    return any(urlparse(url).hostname not in permitted for url in URL.findall(text))


def bare_host_off_allowlist(text: str, allowed: Iterable[str]) -> bool:
    """True when a scheme-less host (dotted name or IPv4, then `/` or `:port`) is not allowed."""
    permitted = {host.lower() for host in allowed}
    return any(host.lower() not in permitted for host in BARE_HOST.findall(URL.sub(" ", text)))


def error_marker(state_env: str, state_name: str) -> Path:
    return Path(os.environ.get(state_env) or tempfile.gettempdir()) / state_name


def fail_closed_once(marker: Path, hook_name: str, exc: Exception, retry: str) -> str:
    if marker.exists():
        return ""
    try:
        marker.touch()
    except OSError:
        return ""
    return block(f"{hook_name} could not run ({type(exc).__name__}). {retry}")
