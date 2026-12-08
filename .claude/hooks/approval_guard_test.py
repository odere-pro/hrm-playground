"""Approval guard tests: run the hook as Claude Code does (PreToolUse JSON on stdin)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
PY = sys.executable
PLANTED_PERSON = "planted-person-xyz"
BASE = (
    "requirements:\n"
    "  - id: R-M1\n"
    "    given: a file\n"
    "    then: one result\n"
    '    approved_by: ""\n'
    '    approved_on: ""\n'
    "  - id: R-M2\n"
    "    given: a list\n"
    "    then: a count\n"
    "    approved_by: owner-1\n"
    "    approved_on: 2026-12-01\n"
)

pytestmark = pytest.mark.req("SH-HOOKS")


def _run(event: Mapping[str, object] | None, state_dir: Path, raw: str | None = None) -> str:
    env = {**os.environ, "APPROVAL_GUARD_STATE_DIR": str(state_dir)}
    p = subprocess.run(
        [PY, str(HERE / "approval_guard.py")],
        input=raw if raw is not None else json.dumps(event),
        capture_output=True,
        text=True,
        check=True,
        env=env,
    )
    return p.stdout


def _target(tmp_path: Path) -> Path:
    path = tmp_path / "spec" / "acceptance.yaml"
    path.parent.mkdir()
    path.write_text(BASE)
    return path


def _edit(path: Path, old: str, new: str, tool: str = "Edit") -> dict[str, object]:
    edit = {"old_string": old, "new_string": new}
    body = {"edits": [edit]} if tool == "MultiEdit" else edit
    return {"tool_name": tool, "tool_input": {"file_path": str(path), **body}}


def _blocked(out: str) -> str:
    answer = json.loads(out)
    assert answer["decision"] == "block"
    return str(answer["reason"])


@pytest.mark.parametrize("tool", ["Edit", "MultiEdit"])
def test_an_agent_edit_of_approved_by_blocks(tool: str, tmp_path: Path) -> None:
    path = _target(tmp_path)
    event = _edit(path, '    approved_by: ""\n', f"    approved_by: {PLANTED_PERSON}\n", tool)
    reason = _blocked(_run(event, tmp_path))
    assert "approval-edit" in reason and PLANTED_PERSON not in reason


@pytest.mark.parametrize("tool", ["Edit", "MultiEdit"])
def test_an_agent_edit_of_approved_on_blocks(tool: str, tmp_path: Path) -> None:
    path = _target(tmp_path)
    event = _edit(path, '    approved_on: ""\n', "    approved_on: 2026-12-07\n", tool)
    reason = _blocked(_run(event, tmp_path))
    assert "approval-edit" in reason and PLANTED_PERSON not in reason


def test_clearing_an_existing_approval_blocks(tmp_path: Path) -> None:
    path = _target(tmp_path)
    reason = _blocked(_run(_edit(path, "approved_by: owner-1", 'approved_by: ""'), tmp_path))
    assert "approval-edit" in reason and PLANTED_PERSON not in reason


def test_a_write_that_sets_an_approval_blocks(tmp_path: Path) -> None:
    path = _target(tmp_path)
    content = BASE.replace('approved_by: ""', f"approved_by: {PLANTED_PERSON}")
    event = {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": content}}
    reason = _blocked(_run(event, tmp_path))
    assert "approval-edit" in reason and PLANTED_PERSON not in reason


def test_a_write_that_keeps_the_approvals_passes(tmp_path: Path) -> None:
    path = _target(tmp_path)
    content = BASE.replace("then: a count", "then: a new count")
    event = {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": content}}
    assert _run(event, tmp_path) == ""


def test_a_new_requirement_with_empty_approvals_passes(tmp_path: Path) -> None:
    path = _target(tmp_path)
    new = '  - id: R-M3\n    given: x\n    approved_by: ""\n    approved_on: ""\n'
    event = {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": BASE + new}}
    assert _run(event, tmp_path) == ""


def test_an_edit_of_other_fields_passes(tmp_path: Path) -> None:
    path = _target(tmp_path)
    assert _run(_edit(path, "then: one result", "then: two results"), tmp_path) == ""


def test_another_file_passes(tmp_path: Path) -> None:
    other = tmp_path / "notes.yaml"
    other.write_text(BASE)
    assert _run(_edit(other, '    approved_by: ""\n', f"    approved_by: {PLANTED_PERSON}\n"), tmp_path) == ""


def test_other_tools_pass(tmp_path: Path) -> None:
    path = _target(tmp_path)
    event = {"tool_name": "Read", "tool_input": {"file_path": str(path)}}
    assert _run(event, tmp_path) == ""


def test_a_hook_error_blocks_one_time_only(tmp_path: Path) -> None:
    first = _run(None, tmp_path, raw="[1]")
    assert json.loads(first)["decision"] == "block"
    assert _run(None, tmp_path, raw="[1]") == ""
