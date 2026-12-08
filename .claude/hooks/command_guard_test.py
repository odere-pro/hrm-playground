"""Command guard tests: run the hook as Claude Code does (PreToolUse Bash JSON on stdin)."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PY = sys.executable
CONFIG = tomllib.loads((ROOT / "regkit.toml").read_text())["regcheck"]
PLANTED_HOST = "rogue-host.invalid"
PLANTED_VALUE = "planted-value-123"
KEY_VAR = "ANTHROPIC" + "_API_KEY"

pytestmark = pytest.mark.req("SH-HOOKS")

SETTINGS = json.loads((ROOT / ".claude/settings.json").read_text())
needs_command_wiring = pytest.mark.skipif(
    "command_guard.py" not in json.dumps(SETTINGS), reason="settings.json lacks the wiring from out/settings-patch.md"
)


def _pretool_hooks() -> list[tuple[str, str]]:
    return [(g.get("matcher", ""), h["command"]) for g in SETTINGS["hooks"].get("PreToolUse", []) for h in g["hooks"]]


def _run(command: str | None, state_dir: Path, raw: str | None = None) -> str:
    event = {"tool_name": "Bash", "tool_input": {"command": command}}
    env = {**os.environ, "COMMAND_GUARD_STATE_DIR": str(state_dir)}
    p = subprocess.run(
        [PY, str(HERE / "command_guard.py")],
        input=raw if raw is not None else json.dumps(event),
        capture_output=True,
        text=True,
        check=True,
        env=env,
    )
    return p.stdout


def _reason(out: str) -> str:
    answer = json.loads(out)
    assert answer["decision"] == "block"
    return str(answer["reason"])


def test_a_host_off_the_allowlist_blocks_and_names_regkit_toml(tmp_path: Path) -> None:
    reason = _reason(_run(f"python client.py https://{PLANTED_HOST}/v1", tmp_path))
    assert "host-off-allowlist" in reason and "regkit.toml" in reason
    assert PLANTED_HOST not in reason


@pytest.mark.parametrize("index", range(len(CONFIG["allowed_hosts"])))
def test_every_host_from_regkit_toml_passes(index: int, tmp_path: Path) -> None:
    host = CONFIG["allowed_hosts"][index]
    assert _run(f"python client.py https://{host}/v1", tmp_path) == ""


def test_a_bare_host_off_the_allowlist_blocks_and_names_regkit_toml(tmp_path: Path) -> None:
    for text in (f"python client.py {PLANTED_HOST}/v1/chat", f"python client.py {PLANTED_HOST}:8080"):
        reason = _reason(_run(text, tmp_path))
        assert "host-off-allowlist" in reason and "regkit.toml" in reason
        assert PLANTED_HOST not in reason


def test_a_bare_host_from_regkit_toml_passes(tmp_path: Path) -> None:
    host = CONFIG["allowed_hosts"][0]
    assert _run(f"python client.py {host}/v1/chat", tmp_path) == ""


def test_plain_file_names_and_paths_pass(tmp_path: Path) -> None:
    assert _run("python client.py --out data/run.v1/out.json .venv/bin/python", tmp_path) == ""


def test_the_local_route_passes(tmp_path: Path) -> None:
    assert _run("python client.py http://127.0.0.1:11434/api/chat", tmp_path) == ""


@pytest.mark.parametrize(
    "command",
    [
        f"python -c \"import os; os.environ['{KEY_VAR}'] = '{PLANTED_VALUE}'\"",
        f"{KEY_VAR}={PLANTED_VALUE} python script.py",
        f"python3 -c \"import os; os.putenv('{KEY_VAR}', '{PLANTED_VALUE}')\"",
        f"uv run python run.py && export {KEY_VAR}={PLANTED_VALUE}",
    ],
)
def test_setting_a_provider_key_in_a_python_call_blocks_without_text(command: str, tmp_path: Path) -> None:
    reason = _reason(_run(command, tmp_path))
    assert "provider-key-set" in reason
    for planted in (PLANTED_VALUE, KEY_VAR, "python", "putenv"):
        assert planted not in reason


@pytest.mark.parametrize(
    "command",
    ["make check", "git status", f"echo {KEY_VAR}", 'python -c "print(1 == 1)"', "ls referral-check/data"],
)
def test_ordinary_commands_pass(command: str, tmp_path: Path) -> None:
    assert _run(command, tmp_path) == ""


def test_other_tools_pass(tmp_path: Path) -> None:
    event = json.dumps({"tool_name": "Read", "tool_input": {"command": f"https://{PLANTED_HOST}"}})
    assert _run(None, tmp_path, raw=event) == ""


def test_a_hook_error_blocks_one_time_only(tmp_path: Path) -> None:
    first = _run(None, tmp_path, raw="[1]")
    assert json.loads(first)["decision"] == "block"
    assert _run(None, tmp_path, raw="[1]") == ""


def test_a_clean_call_after_an_error_is_judged_on_its_own(tmp_path: Path) -> None:
    _run(None, tmp_path, raw="[1]")
    assert _run("make check", tmp_path) == ""
    assert "host-off-allowlist" in _reason(_run(f"python x.py https://{PLANTED_HOST}", tmp_path))
    assert json.loads(_run(None, tmp_path, raw="[1]"))["decision"] == "block"


def test_command_guard_has_its_file_its_test_and_its_row() -> None:
    hooks = HERE
    assert (hooks / "command_guard.py").is_file()
    assert (hooks / "command_guard_test.py").is_file()
    rows = [ln for ln in (hooks / "AGENTS.md").read_text().splitlines() if ln.startswith("| `command_guard.py`")]
    assert len(rows) == 1


@needs_command_wiring
def test_command_guard_is_wired_in_settings() -> None:
    wired = [(m, c) for m, c in _pretool_hooks() if c.endswith("/.claude/hooks/command_guard.py")]
    assert wired
    assert re.fullmatch(wired[0][0], "Bash")


def test_settings_patch_has_one_wiring_entry_for_the_command_guard() -> None:
    patch = (ROOT / "out/settings-patch.md").read_text()
    commands = [ln for ln in patch.splitlines() if '"command"' in ln and "command_guard.py" in ln]
    assert len(commands) == 1
