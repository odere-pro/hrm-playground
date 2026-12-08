"""AI inventory check: roles in models.yaml, Gateway.run call sites, and model calls outside the gateway.

Renders docs/ai-inventory.md from code. Exits 1 when a role has no owner, a call site names an unknown
role, app code calls a provider outside the gateway, or the page differs from the render.
Prints places and counts, never source text. `--write` refreshes the page.
"""

from __future__ import annotations

import argparse
import ast
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import TypeGuard

from caseshared.gateway.config import ConfigError, ModelsConfig, load_config
from scripts.import_rules import ImportRules, ImportRulesError, load_import_rules

ASSUMPTION = "[Assumption]"
PAGE = Path("docs/ai-inventory.md")
DATA_CLASS = {
    "ollama": "synthetic only; stays on this machine",
    "openrouter": "synthetic only; zero data retention route",
    "openai_compatible": "set by the AI Gateway contract",
}
UNKNOWN_ROLE = "?"


@dataclass(frozen=True)
class CallSite:
    path: str
    function: str
    role: str


def _string_constants(tree: ast.Module) -> dict[str, str]:
    found: dict[str, str] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            found.update({t.id: node.value.value for t in node.targets if isinstance(t, ast.Name)})
    return found


def _receiver_name(node: ast.expr) -> str:
    if isinstance(node, ast.Name):
        return node.id
    return node.attr if isinstance(node, ast.Attribute) else ""


def _is_gateway_run(node: ast.AST) -> TypeGuard[ast.Call]:
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "run"
        and "gateway" in _receiver_name(node.func.value).lower()
    )


def _role_of(call: ast.Call, constants: dict[str, str]) -> str:
    first = call.args[0] if call.args else None
    if isinstance(first, ast.Constant) and isinstance(first.value, str):
        return first.value
    if isinstance(first, ast.Name):
        return constants.get(first.id, UNKNOWN_ROLE)
    return UNKNOWN_ROLE


def call_sites(source: str, rel: str) -> list[CallSite]:
    tree = ast.parse(source)
    constants = _string_constants(tree)
    sites = []
    for scope in ast.walk(tree):
        if not isinstance(scope, ast.FunctionDef | ast.AsyncFunctionDef):
            continue
        inner = {
            id(n)
            for sub in ast.walk(scope)
            if sub is not scope and isinstance(sub, ast.FunctionDef | ast.AsyncFunctionDef)
            for n in ast.walk(sub)
        }
        sites += [
            CallSite(rel, scope.name, _role_of(n, constants))
            for n in ast.walk(scope)
            if _is_gateway_run(n) and id(n) not in inner
        ]
    return sorted(sites, key=lambda s: (s.path, s.function, s.role))


def is_app_code(path: Path) -> bool:
    name = path.name
    return not (name.startswith("test_") or name.endswith("_test.py") or name == "testkit.py" or "tests" in path.parts)


def scan_dirs(root: Path) -> tuple[list[Path], Path]:
    config = tomllib.loads((root / "regkit.toml").read_text(encoding="utf-8"))
    factory = root / str(config["regcheck"]["gateway_factory"])
    apps = [str(a) for a in config["project"]["apps"]]
    return [root / "shared" / "src", *[root / a / "src" for a in apps]], factory


def scan_code(root: Path, rules: ImportRules) -> tuple[list[CallSite], list[str]]:
    dirs, factory = scan_dirs(root)
    sites: list[CallSite] = []
    bypasses: list[str] = []
    for base in dirs:
        for path in sorted(base.rglob("*.py")) if base.is_dir() else []:
            if not is_app_code(path):
                continue
            rel = path.relative_to(root).as_posix()
            text = path.read_text(encoding="utf-8")
            if path != factory and rules.has_provider_import(text):
                bypasses.append(f"{rel}: provider import outside the gateway factory")
            if factory.parent not in path.parents and rules.has_http_client(text):
                bypasses.append(f"{rel}: HTTP client outside the gateway")
            sites += call_sites(text, rel)
    return sites, bypasses


def role_rows(cfg: ModelsConfig) -> list[tuple[str, str, str, str, str]]:
    rows = []
    for name, role in cfg.roles.items():
        model = cfg.models[role.primary]
        route = cfg.routes[model.route]
        owner = f"{role.owner} {ASSUMPTION}" if role.owner else ""
        rows.append((name, role.primary, f"{model.route} ({route.kind})", DATA_CLASS[route.kind], owner))
    return rows


def render(cfg: ModelsConfig, sites: list[CallSite]) -> str:
    lines = [
        "# AI inventory",
        "",
        f"**Bottom line:** the code uses {len(cfg.roles)} model roles. It has {len(sites)} gateway call site(s). "
        "Run `make ai-inventory` to check this page against `models.yaml` and the code.",
        "",
        "Source: `models.yaml` and a scan of app code. Refresh with `uv run python -m scripts.ai_inventory --write`.",
        "",
        "## Roles",
        "",
        "| Role | Model | Route | Data class | Owner |",
        "|---|---|---|---|---|",
        *[f"| {' | '.join(row)} |" for row in role_rows(cfg)],
        "",
        f"Each owner is a role name, not a person. Every owner is an {ASSUMPTION} until the owner confirms it (O-4).",
        "",
        "## Gateway call sites",
        "",
        "| File | Function | Role |",
        "|---|---|---|",
        *[f"| `{s.path}` | `{s.function}` | {s.role} |" for s in sites],
        "",
        "## Regulations",
        "",
        "- AI Act: this page lists each AI system part and who owns it.",
        "- NIS2: this page lists each model supplier and route.",
        "",
    ]
    return "\n".join(lines)


def findings(cfg: ModelsConfig, sites: list[CallSite], bypasses: list[str]) -> list[str]:
    problems = [f"role {name}: no owner" for name, role in cfg.roles.items() if not role.owner]
    problems += [f"{s.path}: call site in {s.function} names unknown role" for s in sites if s.role not in cfg.roles]
    return problems + bypasses


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    root: Path = args.root
    try:
        cfg = load_config(root / "models.yaml")
    except ConfigError as exc:
        print(f"ai-inventory: {exc}")
        return 1
    try:
        rules = load_import_rules(root)
    except ImportRulesError as exc:
        print(f"ai-inventory: {exc}")
        return 1
    sites, bypasses = scan_code(root, rules)
    problems = findings(cfg, sites, bypasses)
    page = root / PAGE
    expected = render(cfg, sites)
    if args.write and not problems:
        page.write_text(expected, encoding="utf-8")
    elif not page.is_file() or page.read_text(encoding="utf-8") != expected:
        problems.append(f"{PAGE.as_posix()}: differs from the code; run python -m scripts.ai_inventory --write")
    print("\n".join(problems))
    print(f"ai-inventory: {len(cfg.roles)} roles, {len(sites)} call sites, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
