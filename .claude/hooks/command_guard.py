"""PreToolUse (Bash): block shell commands that bypass the model gateway or set a provider key (hard rules 2, 10).

Reads `allowed_hosts` from `regkit.toml` [regcheck] through `hooklib`. The message holds kinds only,
never the command, a host or a key value. curl and wget stay in the settings deny rules.
Fails closed on an internal error, but never twice in a row, so Claude is never stuck.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

from hooklib import (
    bare_host_off_allowlist,
    block,
    error_marker,
    fail_closed_once,
    load_config,
    off_allowlist,
    read_event,
)

STATE_ENV = "COMMAND_GUARD_STATE_DIR"
STATE_NAME = "command_guard.error"
KEY_NAME = r"[A-Z][A-Z0-9_]*(?:API_KEY|SECRET_KEY|AUTH_TOKEN)"
PYTHON_CALL = re.compile(r"\bpython[\d.]*\b|\.py\b|\buv\s+run\b|\bnode\b")
KEY_ASSIGNMENT = re.compile(rf"\b{KEY_NAME}[\"'\]]*\s*=(?!=)|\b(?:putenv|setdefault)\(\s*[\"']{KEY_NAME}\b")


def problem_kinds(command: str, config: dict[str, Any]) -> list[str]:
    kinds = []
    hosts = config["allowed_hosts"]
    if off_allowlist(command, hosts) or bare_host_off_allowlist(command, hosts):
        kinds.append("host-off-allowlist")
    if PYTHON_CALL.search(command) and KEY_ASSIGNMENT.search(command):
        kinds.append("provider-key-set")
    return kinds


def decide(event: dict[str, Any], config: dict[str, Any]) -> str:
    if event.get("tool_name") != "Bash":
        return ""
    kinds = problem_kinds(str((event.get("tool_input") or {}).get("command", "")), config)
    if not kinds:
        return ""
    return block(
        f"Hard rules 2 and 10. Blocked kinds: {', '.join(kinds)}. "
        "Model calls go through `Gateway.run`; hosts come from `allowed_hosts` in regkit.toml. "
        "Keys reach code only through the environment the owner sets."
    )


def _marker() -> Path:
    return error_marker(STATE_ENV, STATE_NAME)


def main() -> int:
    try:
        out = decide(read_event(), load_config())
        _marker().unlink(missing_ok=True)
    except Exception as exc:  # noqa: BLE001 - fail closed once
        out = fail_closed_once(_marker(), "command_guard", exc, "Retry the command once; run `make check`.")
    if out:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
