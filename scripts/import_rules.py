"""Provider-import rule shared by `ai_inventory` and the `gateway_guard` hook (stdlib only).

Reads regkit.toml [imports]: `provider_pattern` (module names that are provider SDKs),
`models_allowlist` (the generic `pydantic_ai.models` names and submodules), `http_client_pattern`
(module names that are HTTP clients), `http_call_pattern` (HTTP client call shapes) and
`http_client_exempt_paths` (path prefixes exempt from the HTTP-client rule only; read by
`load_http_exempt_paths`, not by `load_import_rules`). Any other
`pydantic_ai.models` name or submodule is provider-specific. A missing or invalid section raises
`ImportRulesError`; callers fail closed with its message.
"""

from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SECTION = "imports"
EXEMPT_KEY = "http_client_exempt_paths"
LINE_START = r"^[ \t]*(?:from|import)[ \t]+"
MODELS_FROM = re.compile(
    r"^[ \t]*from[ \t]+pydantic_ai\.models(?:\.(\w+))?[ \t]*(?:import[ \t]*(\([^)]*\)|[^\n]*))?", re.M
)
MODELS_IMPORT = re.compile(r"^[ \t]*import[ \t]+pydantic_ai\.models\.(\w+)", re.M)


class ImportRulesError(Exception):
    """regkit.toml [imports] is missing or invalid."""


@dataclass(frozen=True)
class ImportRules:
    provider: re.Pattern[str]
    allowlist: frozenset[str]
    http_import: re.Pattern[str]
    http_call: re.Pattern[str]

    def has_http_client(self, text: str) -> bool:
        return bool(self.http_import.search(text) or self.http_call.search(text))

    def has_provider_import(self, text: str) -> bool:
        return bool(self.provider.search(text)) or self._models_import_is_provider(text)

    def _models_import_is_provider(self, text: str) -> bool:
        if any(m.group(1) not in self.allowlist for m in MODELS_IMPORT.finditer(text)):
            return True
        return any(self._from_models_is_provider(m) for m in MODELS_FROM.finditer(text))

    def _from_models_is_provider(self, match: re.Match[str]) -> bool:
        submodule, imported = match.group(1), match.group(2)
        if submodule is not None:
            return submodule not in self.allowlist
        if imported is None:
            return False
        names = [part.split(" as ")[0].strip(" \t\r\n\\()") for part in re.sub(r"#[^\n]*", "", imported).split(",")]
        names = [name for name in names if name]
        return not names or any(name not in self.allowlist for name in names)


def _fail(detail: str) -> ImportRulesError:
    return ImportRulesError(f"regkit.toml [{SECTION}]: {detail}")


def _section(root: Path) -> dict[str, Any]:
    try:
        data = tomllib.loads((root / "regkit.toml").read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise ImportRulesError(f"regkit.toml cannot be read ({type(exc).__name__})") from exc
    section = data.get(SECTION)
    if not isinstance(section, dict):
        raise _fail("section is missing")
    return section


def _pattern(section: dict[str, Any], key: str, template: str = "{}") -> re.Pattern[str]:
    value = section.get(key)
    if not isinstance(value, str) or not value:
        raise _fail(f"key {key} is missing or not a non-empty string")
    try:
        return re.compile(template.format(value), re.M)
    except re.error as exc:
        raise _fail(f"key {key} is not a valid regex") from exc


def load_import_rules(root: Path) -> ImportRules:
    section = _section(root)
    pattern = section.get("provider_pattern")
    if not isinstance(pattern, str) or not pattern:
        raise _fail("key provider_pattern is missing or not a non-empty string")
    allowlist = section.get("models_allowlist")
    if not isinstance(allowlist, list) or not allowlist or not all(isinstance(n, str) and n for n in allowlist):
        raise _fail("key models_allowlist is missing or not a non-empty list of strings")
    try:
        provider = re.compile(f"{LINE_START}(?:{pattern})\\b", re.M)
    except re.error as exc:
        raise _fail("key provider_pattern is not a valid regex") from exc
    http_import = _pattern(section, "http_client_pattern", LINE_START + "(?:{})\\b")
    http_call = _pattern(section, "http_call_pattern")
    return ImportRules(provider=provider, allowlist=frozenset(allowlist), http_import=http_import, http_call=http_call)


def load_http_exempt_paths(root: Path) -> tuple[str, ...]:
    value = _section(root).get(EXEMPT_KEY)
    if not isinstance(value, list) or not value or not all(isinstance(p, str) and p for p in value):
        raise _fail(f"key {EXEMPT_KEY} is missing or not a non-empty list of strings")
    return tuple(value)
