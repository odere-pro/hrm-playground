"""Gateway guard tests: run the hook as Claude Code does (PreToolUse JSON on stdin)."""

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
FACTORY = ROOT / CONFIG["gateway_factory"]
APP_FILE = ROOT / "referral-check/src/refcheck/planted_module.py"
PLANTED_IMPORT = "import " + "anthropic"
PLANTED_HOST = "rogue-host.invalid"
PLANTED_CALL = "requests." + "post(target)"

pytestmark = pytest.mark.req("SH-HOOKS")

SETTINGS = json.loads((ROOT / ".claude/settings.json").read_text())
needs_gateway_wiring = pytest.mark.skipif(
    "gateway_guard.py" not in json.dumps(SETTINGS), reason="settings.json lacks the wiring from out/settings-patch.md"
)


def _pretool_hooks() -> list[tuple[str, str]]:
    return [(g.get("matcher", ""), h["command"]) for g in SETTINGS["hooks"].get("PreToolUse", []) for h in g["hooks"]]


def _run(event: object, state_dir: Path, raw: str | None = None, root: Path | None = None) -> str:
    env = {**os.environ, "GATEWAY_GUARD_STATE_DIR": str(state_dir)}
    if root is not None:
        env["GATEWAY_GUARD_ROOT"] = str(root)
    p = subprocess.run(
        [PY, str(HERE / "gateway_guard.py")],
        input=raw if raw is not None else json.dumps(event),
        capture_output=True,
        text=True,
        check=True,
        env=env,
    )
    return p.stdout


def _write(path: Path, content: str) -> dict[str, object]:
    return {"tool_name": "Write", "tool_input": {"file_path": str(path), "content": content}}


def _reason(out: str) -> str:
    answer = json.loads(out)
    assert answer["decision"] == "block"
    return str(answer["reason"])


def test_provider_import_outside_the_factory_blocks(tmp_path: Path) -> None:
    reason = _reason(_run(_write(APP_FILE, f"{PLANTED_IMPORT}\n"), tmp_path))
    assert "provider-import" in reason


def test_provider_import_inside_the_factory_passes(tmp_path: Path) -> None:
    assert FACTORY.suffix == ".py"
    assert _run(_write(FACTORY, f"{PLANTED_IMPORT}\n"), tmp_path) == ""
    other = FACTORY.with_name("__init__.py")
    assert "provider-import" in _reason(_run(_write(other, f"{PLANTED_IMPORT}\n"), tmp_path))


def test_url_host_off_the_allowlist_blocks(tmp_path: Path) -> None:
    reason = _reason(_run(_write(APP_FILE, f'URL = "https://{PLANTED_HOST}/v1"\n'), tmp_path))
    assert "url-host-off-allowlist" in reason


def test_url_host_on_the_allowlist_passes(tmp_path: Path) -> None:
    host = CONFIG["allowed_hosts"][0]
    assert _run(_write(APP_FILE, f'URL = "https://{host}/v1"\n'), tmp_path) == ""


def test_http_client_call_in_app_code_blocks(tmp_path: Path) -> None:
    edit = {"tool_name": "Edit", "tool_input": {"file_path": str(APP_FILE), "new_string": f"{PLANTED_CALL}\n"}}
    assert "http-client-outside-gateway" in _reason(_run(edit, tmp_path))


def test_http_client_import_inside_the_gateway_passes(tmp_path: Path) -> None:
    client = ROOT / CONFIG["gateway_client"]
    assert _run(_write(client, "import httpx\n"), tmp_path) == ""


def test_multi_edit_is_scanned_in_every_edit(tmp_path: Path) -> None:
    edits = [{"new_string": "x = 1\n"}, {"new_string": f"{PLANTED_IMPORT}\n"}]
    event = {"tool_name": "MultiEdit", "tool_input": {"file_path": str(APP_FILE), "edits": edits}}
    assert "provider-import" in _reason(_run(event, tmp_path))


def test_message_names_the_rule_and_holds_no_planted_text(tmp_path: Path) -> None:
    content = f'{PLANTED_IMPORT}\n{PLANTED_CALL}\nURL = "https://{PLANTED_HOST}/v1"\n'
    reason = _reason(_run(_write(APP_FILE, content), tmp_path))
    assert "Hard rule 2" in reason and "Use `Gateway.run`" in reason
    assert "referral-check/src/refcheck/planted_module.py" in reason
    for planted in ("anthropic", PLANTED_HOST, "requests", "target"):
        assert planted not in reason


@pytest.mark.parametrize(
    "event",
    [
        _write(ROOT / "referral-check/src/refcheck/test_planted.py", f"{PLANTED_IMPORT}\n"),
        _write(ROOT / "docs/note.md", f"{PLANTED_IMPORT} https://{PLANTED_HOST}\n"),
        _write(Path("/elsewhere/outside.py"), f"{PLANTED_IMPORT}\n"),
        {"tool_name": "Read", "tool_input": {"file_path": str(APP_FILE)}},
    ],
)
def test_tests_docs_outside_paths_and_other_tools_pass(event: object, tmp_path: Path) -> None:
    assert _run(event, tmp_path) == ""


def test_a_hook_error_blocks_one_time_only(tmp_path: Path) -> None:
    first = _run(None, tmp_path, raw="[1]")
    assert json.loads(first)["decision"] == "block"
    assert _run(None, tmp_path, raw="[1]") == ""


def test_a_clean_call_after_an_error_is_judged_on_its_own(tmp_path: Path) -> None:
    _run(None, tmp_path, raw="[1]")
    assert _run(_write(APP_FILE, "x = 1\n"), tmp_path) == ""
    assert "provider-import" in _reason(_run(_write(APP_FILE, f"{PLANTED_IMPORT}\n"), tmp_path))
    assert json.loads(_run(None, tmp_path, raw="[1]"))["decision"] == "block"


IMPORT_CASES = [
    ("from pydantic_ai.models import Model\n", False),
    ("from pydantic_ai.models.function import FunctionModel\n", False),
    ("from pydantic_ai.models import (\n    Model,\n    fallback,\n)\n", False),
    ("from pydantic_ai.models.openai import OpenAIModel\n", True),
    ("import pydantic_ai.models.anthropic\n", True),
    ("from pydantic_ai.providers.openai import OpenAIProvider\n", True),
    ("from pydantic_ai.models.brandnew import Thing\n", True),
    ("from pydantic_ai.models import KnownModelName\n", True),
    ("from langchain_community import x\n", True),
    ("from langchain_openai import ChatOpenAI\n", True),
]


@pytest.mark.parametrize(("text", "blocked"), IMPORT_CASES)
def test_shared_import_rule_decides_outside_the_factory(text: str, blocked: bool, tmp_path: Path) -> None:
    out = _run(_write(APP_FILE, text), tmp_path)
    assert ("provider-import" in _reason(out)) if blocked else out == ""


def test_testkit_with_the_function_model_passes(tmp_path: Path) -> None:
    testkit = ROOT / "referral-check/src/refcheck/testkit.py"
    assert _run(_write(testkit, "from pydantic_ai.models.function import FunctionModel\n"), tmp_path) == ""


def test_the_provider_rule_lives_only_in_regkit_toml() -> None:
    text = (HERE / "gateway_guard.py").read_text()
    assert "langchain_" not in text and "anthropic|" not in text and "providers" not in text


@pytest.mark.parametrize(
    "toml",
    [
        "[regcheck]\n",
        '[imports]\nmodels_allowlist = ["Model"]\n',
        '[imports]\nprovider_pattern = "("\nmodels_allowlist = ["Model"]\n',
        '[imports]\nprovider_pattern = "openai"\nmodels_allowlist = []\n',
    ],
)
def test_a_missing_or_invalid_import_section_fails_closed_with_a_message(toml: str, tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    base = (ROOT / "regkit.toml").read_text().split("[imports]")[0]
    (root / "regkit.toml").write_text(base + toml.replace("[regcheck]\n", ""))
    reason = _reason(_run(_write(root / "referral-check/src/x/mod.py", "x = 1\n"), tmp_path, root=root))
    assert "regkit.toml [imports]" in reason and "Traceback" not in reason
    assert _run(_write(root / "docs/regkit.md", "x"), tmp_path, root=root) == ""


SCRIPT_HTTP = "import " + "httpx\n"
EXEMPT_KEY = "http_client_exempt_paths"


@pytest.mark.parametrize(
    ("rel", "blocked"),
    [
        ("scripts/probe.py", False),
        ("shared/src/caseshared/util.py", True),
        ("referral-check/src/refcheck/planted_module.py", True),
    ],
)
def test_http_client_import_is_exempt_only_under_the_exempt_paths(rel: str, blocked: bool, tmp_path: Path) -> None:
    out = _run(_write(ROOT / rel, SCRIPT_HTTP), tmp_path)
    assert ("http-client-outside-gateway" in _reason(out)) if blocked else out == ""


@pytest.mark.parametrize(
    ("rel", "text", "kind"),
    [
        ("scripts/probe.py", f"{PLANTED_IMPORT}\n", "provider-import"),
        ("referral-check/eval/probe.py", f"{PLANTED_IMPORT}\n", "provider-import"),
        ("scripts/probe.py", f'URL = "https://{PLANTED_HOST}/v1"\n', "url-host-off-allowlist"),
    ],
)
def test_the_exempt_path_keeps_the_provider_and_host_rules(rel: str, text: str, kind: str, tmp_path: Path) -> None:
    assert kind in _reason(_run(_write(ROOT / rel, text), tmp_path))


def test_the_eval_folder_keeps_the_http_client_rule(tmp_path: Path) -> None:
    out = _run(_write(ROOT / "referral-check/eval/probe.py", SCRIPT_HTTP), tmp_path)
    assert "http-client-outside-gateway" in _reason(out)


def test_an_edit_to_doctor_with_its_loopback_call_passes(tmp_path: Path) -> None:
    doctor = ROOT / "scripts/doctor.py"
    loopback = "import urllib.request\nurllib.request.urlopen('http://127.0.0.1:11434/api/tags')\n"
    edit = {"tool_name": "Edit", "tool_input": {"file_path": str(doctor), "new_string": loopback}}
    assert _run(edit, tmp_path) == ""


def test_the_exempt_key_is_read_from_regkit_toml_only() -> None:
    assert "scripts/" not in (HERE / "gateway_guard.py").read_text()


@pytest.mark.parametrize("replacement", ["", f'{EXEMPT_KEY} = "scripts/"\n'])
def test_a_missing_or_wrong_type_exempt_key_blocks_with_its_name(replacement: str, tmp_path: Path) -> None:
    root = tmp_path / "repo"
    root.mkdir()
    lines = (ROOT / "regkit.toml").read_text().splitlines(keepends=True)
    swapped = [replacement if line.startswith(EXEMPT_KEY) else line for line in lines]
    (root / "regkit.toml").write_text("".join(swapped))
    reason = _reason(_run(_write(root / "scripts/probe.py", "x = 1\n"), tmp_path, root=root))
    assert EXEMPT_KEY in reason and "Traceback" not in reason


def test_gateway_guard_has_its_file_its_test_and_its_row() -> None:
    hooks = HERE
    assert (hooks / "gateway_guard.py").is_file()
    assert (hooks / "gateway_guard_test.py").is_file()
    rows = [ln for ln in (hooks / "AGENTS.md").read_text().splitlines() if ln.startswith("| `gateway_guard.py`")]
    assert len(rows) == 1


@needs_gateway_wiring
def test_gateway_guard_is_wired_in_settings() -> None:
    wired = [(m, c) for m, c in _pretool_hooks() if c.endswith("/.claude/hooks/gateway_guard.py")]
    assert wired
    for tool in ("Write", "Edit", "MultiEdit"):
        assert re.fullmatch(wired[0][0], tool)


def test_settings_patch_has_one_wiring_entry_for_the_gateway_guard() -> None:
    patch = (ROOT / "out/settings-patch.md").read_text()
    commands = [ln for ln in patch.splitlines() if '"command"' in ln and "gateway_guard.py" in ln]
    assert len(commands) == 1
