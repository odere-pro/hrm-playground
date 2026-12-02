"""Hook tests: run each local hook as Claude Code does (JSON on stdin)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import stop_gate  # noqa: E402

pytestmark = pytest.mark.req("SH-HOOKS")
PY = sys.executable


def _hook(name: str, event: object) -> str:
    p = subprocess.run([PY, str(HERE / name)], input=json.dumps(event), capture_output=True, text=True, check=True)
    return p.stdout


def _write(path: str, content: str) -> dict[str, object]:
    return {"tool_name": "Write", "tool_input": {"file_path": path, "content": content}}


def test_format_hook_is_silent_on_non_python() -> None:
    assert _hook("post_edit_format.py", _write("/r/notes.md", "x")) == ""


@pytest.mark.skipif(not (HERE.parents[1] / ".venv/bin/ruff").is_file(), reason="ruff not installed in .venv")
def test_format_hook_formats_and_applies_safe_fixes(tmp_path: Path) -> None:
    src = tmp_path / "edited.py"
    src.write_text("import os\nx=1\n")
    assert _hook("post_edit_format.py", _write(str(src), "")) == ""
    text = src.read_text()
    assert "import os" not in text and "x = 1\n" in text


def test_format_hook_fails_open_on_a_bad_event() -> None:
    p = subprocess.run(
        [PY, str(HERE / "post_edit_format.py")], input="[1]", capture_output=True, text=True, check=False
    )
    assert p.returncode == 0 and p.stdout == ""


def test_stop_gate_blocks_on_a_red_gate_and_lets_go_when_active() -> None:
    def run(cmd: list[str]) -> tuple[int, str]:
        if cmd[:2] == ["git", "status"]:
            return 0, " M file.py\n"
        return (1, "FAIL GDPR-02 email outside synthetic data\n") if "regkit_privacy.scan" in " ".join(cmd) else (0, "")

    out = stop_gate.decide({}, run)
    assert json.loads(out)["decision"] == "block" and "pii-scan" in out
    assert stop_gate.decide({"stop_hook_active": True}, run) == ""


def test_stop_gate_is_silent_on_a_clean_tree() -> None:
    assert stop_gate.decide({}, lambda cmd: (0, "")) == ""
