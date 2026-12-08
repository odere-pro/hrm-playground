"""Shared edge for the local hooks: read the event, answer in Claude Code's JSON shapes.

The stop gate fails closed (vault: security/Guardrails in Claude Code): an internal error blocks
with one reason, instead of letting the stop through.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]


def read_event(stream: Any = None) -> dict[str, Any]:
    raw = (stream or sys.stdin).read()
    data = json.loads(raw) if raw.strip() else {}
    if not isinstance(data, dict):
        raise ValueError("event is not a JSON object")
    return data


def block(reason: str) -> str:
    return json.dumps({"decision": "block", "reason": reason})
