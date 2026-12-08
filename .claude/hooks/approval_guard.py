"""PreToolUse (Write, Edit, MultiEdit): block an agent edit of `approved_by` or `approved_on` (hard rule 6).

A person approves the intent in `acceptance.yaml`; no agent does. The hook compares the approval
values of each requirement before and after the edit. Other fields pass. The message holds kinds
only, never a value. Fails closed on an internal error, but never twice in a row.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

from hooklib import ROOT, block, error_marker, fail_closed_once, read_event

STATE_ENV = "APPROVAL_GUARD_STATE_DIR"
STATE_NAME = "approval_guard.error"
GUARDED_FILE = "acceptance.yaml"
EDIT_TOOLS = {"Write", "Edit", "MultiEdit"}
ID_LINE = re.compile(r"^\s*-?\s*id:\s*(\S+)")
APPROVAL_LINE = re.compile(r"^\s*(approved_by|approved_on)\s*:\s*(.*?)\s*$")
EMPTY = ("", "")


def _clean(value: str) -> str:
    return value.strip().strip("\"'").strip()


def approvals(text: str) -> dict[str, tuple[str, str]]:
    """Map each requirement ID to its (approved_by, approved_on) values."""
    found: dict[str, dict[str, str]] = {}
    current = ""
    for line in text.splitlines():
        id_match = ID_LINE.match(line)
        if id_match:
            current = id_match.group(1)
            found.setdefault(current, {})
            continue
        approval = APPROVAL_LINE.match(line)
        if approval and current:
            found[current][approval.group(1)] = _clean(approval.group(2))
    return {rid: (v.get("approved_by", ""), v.get("approved_on", "")) for rid, v in found.items()}


def approvals_changed(before: str, after: str) -> bool:
    old, new = approvals(before), approvals(after)
    if any(new[rid] != old.get(rid, EMPTY) for rid in new):
        return True
    return any(values != EMPTY and rid not in new for rid, values in old.items())


def _apply(text: str, old: str, new: str, replace_all: bool) -> str:
    return text.replace(old, new) if replace_all else text.replace(old, new, 1)


def result_text(tool: str, tool_input: dict[str, Any], current: str) -> str:
    if tool == "Write":
        return str(tool_input.get("content", ""))
    edits = tool_input.get("edits") if tool == "MultiEdit" else [tool_input]
    text = current
    for edit in edits or []:
        old, new = str(edit.get("old_string", "")), str(edit.get("new_string", ""))
        text = _apply(text, old, new, bool(edit.get("replace_all")))
    return text


def _current_text(path: Path) -> str:
    return path.read_text() if path.is_file() else ""


def decide(event: dict[str, Any], root: Path = ROOT) -> str:
    tool = event.get("tool_name")
    tool_input = event.get("tool_input") or {}
    raw = str(tool_input.get("file_path", ""))
    if tool not in EDIT_TOOLS or Path(raw).name != GUARDED_FILE:
        return ""
    current = _current_text(Path(raw) if Path(raw).is_absolute() else root / raw)
    if not approvals_changed(current, result_text(str(tool), tool_input, current)):
        return ""
    return block(
        "Hard rule 6. Blocked kind: approval-edit. A person sets `approved_by` and `approved_on` "
        "in acceptance.yaml. Edit other fields only, and ask the owner to approve."
    )


def _marker() -> Path:
    return error_marker(STATE_ENV, STATE_NAME)


def main() -> int:
    try:
        out = decide(read_event())
        _marker().unlink(missing_ok=True)
    except Exception as exc:  # noqa: BLE001 - fail closed once
        out = fail_closed_once(_marker(), "approval_guard", exc, "Retry the edit once; run `make check`.")
    if out:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
