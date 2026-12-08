"""PreToolUse (Write, Edit, MultiEdit): block code that bypasses the model gateway (hard rule 2).

Reads `allowed_hosts` and `gateway_factory` from `regkit.toml` [regcheck]. Scans only the new text of
a Python file outside tests. The message holds kinds and paths, never the text it matched.
Fails closed on an internal error, but never twice in a row, so Claude is never stuck.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any

from hooklib import ROOT, block, error_marker, fail_closed_once, load_config, off_allowlist, read_event

sys.path.insert(0, str(ROOT))
from scripts.import_rules import ImportRules, ImportRulesError, load_http_exempt_paths, load_import_rules

ROOT_ENV = "GATEWAY_GUARD_ROOT"

WRITE_TOOLS = frozenset({"Write", "Edit", "MultiEdit"})
STATE_ENV = "GATEWAY_GUARD_STATE_DIR"
STATE_NAME = "gateway_guard.error"


def new_texts(event: dict[str, Any]) -> list[str]:
    tool_input = event.get("tool_input") or {}
    if event.get("tool_name") == "Write":
        return [str(tool_input.get("content", ""))]
    if event.get("tool_name") == "Edit":
        return [str(tool_input.get("new_string", ""))]
    return [str(edit.get("new_string", "")) for edit in tool_input.get("edits", [])]


def relative_path(event: dict[str, Any], root: Path = ROOT) -> str | None:
    raw = (event.get("tool_input") or {}).get("file_path")
    if not raw:
        return None
    try:
        return Path(raw).resolve().relative_to(root).as_posix()
    except ValueError:
        return None


def is_app_code(rel: str) -> bool:
    name = Path(rel).name
    is_test = name.startswith("test_") or name.endswith("_test.py")
    return rel.endswith(".py") and not is_test and not rel.startswith((".claude/", ".venv/"))


def problem_kinds(
    text: str, rel: str, config: dict[str, Any], rules: ImportRules, http_exempt: tuple[str, ...] = ()
) -> list[str]:
    factory = str(config["gateway_factory"])
    gateway_dir = Path(factory).parent.as_posix() + "/"
    kinds = []
    if rules.has_provider_import(text) and rel != factory:
        kinds.append("provider-import")
    if off_allowlist(text, config["allowed_hosts"]):
        kinds.append("url-host-off-allowlist")
    if rules.has_http_client(text) and not rel.startswith((gateway_dir, *http_exempt)):
        kinds.append("http-client-outside-gateway")
    return kinds


def decide(event: dict[str, Any], config: dict[str, Any], root: Path = ROOT) -> str:
    rel = relative_path(event, root)
    if event.get("tool_name") not in WRITE_TOOLS or rel is None or not is_app_code(rel):
        return ""
    rules = load_import_rules(root)
    http_exempt = load_http_exempt_paths(root)
    kinds = sorted({kind for text in new_texts(event) for kind in problem_kinds(text, rel, config, rules, http_exempt)})
    if not kinds:
        return ""
    return block(
        f"Hard rule 2: one model door. Blocked kinds: {', '.join(kinds)}. File: {rel}. "
        "Use `Gateway.run` for every model call; hosts come from `allowed_hosts` in regkit.toml."
    )


def _marker() -> Path:
    return error_marker(STATE_ENV, STATE_NAME)


def _clear_error_marker() -> None:
    _marker().unlink(missing_ok=True)


def _error_answer(exc: Exception) -> str:
    return fail_closed_once(_marker(), "gateway_guard", exc, "Retry the write once; run `make check`.")


def main() -> int:
    root = Path(os.environ.get(ROOT_ENV) or ROOT)
    try:
        out = decide(read_event(), load_config(root), root)
        _clear_error_marker()
    except ImportRulesError as exc:
        out = block(f"gateway_guard fails closed: {exc}. Fix regkit.toml.")
    except Exception as exc:  # noqa: BLE001 - fail closed once
        out = _error_answer(exc)
    if out:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
