"""The harness is wired as designed: local hooks, the four regkit plugins, deny rules, layers, gates."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from regkit_config import apps

pytestmark = pytest.mark.req("SH-HARNESS")
ROOT = Path(__file__).resolve().parents[2]
SETTINGS = json.loads((ROOT / ".claude/settings.json").read_text())
MARKET = "regkit-claude-marketplace"
MARKET_DIR = Path(SETTINGS["extraKnownMarketplaces"][MARKET]["source"]["path"])
needs_market = pytest.mark.skipif(not MARKET_DIR.is_dir(), reason=f"no {MARKET} checkout at the settings path")
APPS = tuple(apps(ROOT))
PLUGINS = ("pii-guard", "reg-check", "house-rules", "work-log")
LOCAL_SKILLS = {"build-step", "verify", "eval-run", "export", "port-step", "dataset", "compliance-review"}
LOCAL_RULES = {"evals.md", "privacy.md", "python.md", "regulations.md"}


def _hooks(config: dict[str, Any], event: str) -> list[tuple[str, str]]:
    return [(g.get("matcher", ""), h["command"]) for g in config["hooks"].get(event, []) for h in g["hooks"]]


def _plugin_dir(plugin: str) -> Path:
    return MARKET_DIR / "plugins" / plugin


def _plugin_config(plugin: str) -> dict[str, Any]:
    config: dict[str, Any] = json.loads((_plugin_dir(plugin) / "hooks/hooks.json").read_text())
    return config


@pytest.mark.parametrize(
    ("event", "script", "tools"),
    [
        ("PostToolUse", "post_edit_format.py", ["Write", "Edit", "MultiEdit"]),
        ("Stop", "stop_gate.py", []),
    ],
)
def test_each_local_hook_is_wired_to_its_event_and_tools(event: str, script: str, tools: list[str]) -> None:
    wired = [(m, c) for m, c in _hooks(SETTINGS, event) if c.endswith(f"/.claude/hooks/{script}")]
    assert wired, f"{script} not on {event}"
    for tool in tools:
        assert re.fullmatch(wired[0][0], tool), f"{script}: matcher {wired[0][0]!r} misses {tool}"
    assert (ROOT / ".claude/hooks" / script).is_file()


def test_every_hook_command_points_to_an_existing_script() -> None:
    assert set(SETTINGS["hooks"]) == {"PostToolUse", "Stop"}
    for event in SETTINGS["hooks"]:
        for _, cmd in _hooks(SETTINGS, event):
            script = re.search(r"\.claude/hooks/([\w_]+\.py)", cmd)
            assert script and (ROOT / ".claude/hooks" / script.group(1)).is_file(), cmd


@pytest.mark.parametrize("plugin", PLUGINS)
def test_settings_enable_each_regkit_plugin(plugin: str) -> None:
    assert SETTINGS["enabledPlugins"].get(f"{plugin}@{MARKET}") is True


def test_settings_declare_the_marketplace_as_a_directory() -> None:
    assert SETTINGS["extraKnownMarketplaces"][MARKET]["source"]["source"] == "directory"


@needs_market
def test_marketplace_directory_exists_and_lists_the_four_plugins() -> None:
    listing = json.loads((MARKET_DIR / ".claude-plugin/marketplace.json").read_text())
    assert listing["name"] == MARKET
    sources = {p["name"]: p["source"] for p in listing["plugins"]}
    assert set(PLUGINS) <= set(sources)
    for plugin in PLUGINS:
        assert (MARKET_DIR / sources[plugin]).resolve() == _plugin_dir(plugin).resolve()
        assert (_plugin_dir(plugin) / ".claude-plugin/plugin.json").is_file(), plugin


@needs_market
@pytest.mark.parametrize(
    ("plugin", "event", "script", "tools"),
    [
        ("pii-guard", "UserPromptSubmit", "prompt_pii_guard.py", []),
        ("pii-guard", "PreToolUse", "pii_guard.py", ["Write", "Edit", "MultiEdit"]),
        ("pii-guard", "PreToolUse", "read_pii_guard.py", ["Read", "Bash"]),
        ("pii-guard", "PostToolUse", "output_pii_alert.py", ["Bash", "Grep", "Read", "WebFetch", "mcp__x__y"]),
        ("house-rules", "SessionStart", "session_rules.py", []),
        ("work-log", "Stop", "activity.py", []),
    ],
)
def test_each_plugin_hook_is_wired_to_its_event_and_tools(
    plugin: str, event: str, script: str, tools: list[str]
) -> None:
    wired = [(m, c) for m, c in _hooks(_plugin_config(plugin), event) if c.endswith(f'/scripts/{script}"')]
    assert wired, f"{plugin}: {script} not on {event}"
    for tool in tools:
        assert re.fullmatch(wired[0][0], tool), f"{script}: matcher {wired[0][0]!r} misses {tool}"


@needs_market
@pytest.mark.parametrize("plugin", ["pii-guard", "house-rules", "work-log"])
def test_every_plugin_hook_command_points_to_an_existing_script(plugin: str) -> None:
    config = _plugin_config(plugin)
    commands = [cmd for event in config["hooks"] for _, cmd in _hooks(config, event)]
    assert commands
    for cmd in commands:
        script = re.search(r'"\$\{CLAUDE_PLUGIN_ROOT\}/([\w/]+\.py)"', cmd)
        assert script and (_plugin_dir(plugin) / script.group(1)).is_file(), cmd


@pytest.mark.parametrize(
    "rule", ["Read(**/.env)", "Read(~/Git/.env)", "Bash(curl *)", "Bash(git push*)", "Edit(.claude/settings.json)"]
)
def test_deny_rules_hold(rule: str) -> None:
    assert rule in SETTINGS["permissions"]["deny"]


def test_claude_md_imports_agents_md_and_layers_exist() -> None:
    assert (ROOT / "CLAUDE.md").read_text().startswith("@AGENTS.md")
    assert APPS
    for layer in ("AGENTS.md", "shared/AGENTS.md", *(f"{app}/AGENTS.md" for app in APPS)):
        assert (ROOT / layer).is_file(), layer


def test_local_rules_and_skills_are_the_project_ones_and_the_rest_comes_from_plugins() -> None:
    rules = {p.name: p.read_text() for p in (ROOT / ".claude/rules").glob("*.md")}
    assert set(rules) == LOCAL_RULES
    for name, text in rules.items():
        assert text.startswith("---\npaths:"), name
    skills = {p.parent.name for p in (ROOT / ".claude/skills").glob("*/SKILL.md")}
    assert skills == LOCAL_SKILLS
    assert {p.name for p in (ROOT / ".claude/skills").iterdir() if p.is_dir()} == LOCAL_SKILLS


CODE_ROOTS = ("shared/src", "scripts", ".claude/hooks", *(f"{app}/src" for app in APPS))
SKIP_DIRS = {"__pycache__", ".venv"}


def _feature_folders(root: Path) -> list[Path]:
    folders = set()
    for base in CODE_ROOTS:
        for py in (root / base).rglob("*.py") if (root / base).is_dir() else []:
            is_test = py.name.startswith("test_") or py.name.endswith("_test.py")
            if not is_test and py.name != "__init__.py" and not SKIP_DIRS & set(py.parts):
                folders.add(py.parent)
    return sorted(folders)


def feature_problems(root: Path) -> list[str]:
    """ADR 0006: each folder with code holds an AGENTS.md (≤ 60 lines, public names that exist) and tests."""
    problems = []
    for folder in _feature_folders(root):
        rel = folder.relative_to(root)
        agents = next((a for a in (folder / "AGENTS.md", folder.parent / "AGENTS.md") if a.is_file()), None)
        if agents is None:
            problems.append(f"{rel}: no AGENTS.md")
            continue
        text = agents.read_text()
        if len(text.splitlines()) > 60:
            problems.append(f"{rel}: AGENTS.md over 60 lines")
        if not [*folder.glob("test_*.py"), *folder.glob("*_test.py")]:
            problems.append(f"{rel}: no tests beside the code")
        line = next((ln for ln in text.splitlines() if ln.startswith("Public names:")), "").split("Planned:")[0]
        code = "\n".join(p.read_text() for p in folder.rglob("*.py")) + "\n".join(p.stem for p in folder.iterdir())
        problems += [
            f"{rel}: public name {n} not found"
            for n in re.findall(r"`([A-Za-z_]\w*)`", line)
            if not re.search(rf"\b{n}\b", code)
        ]
    return problems


def test_feature_folders_have_context_and_tests() -> None:
    assert _feature_folders(ROOT)
    assert feature_problems(ROOT) == []


def test_feature_guard_catches_a_bare_folder(tmp_path: Path) -> None:
    bare = tmp_path / "scripts/newfeature"
    bare.mkdir(parents=True)
    (bare / "logic.py").write_text("def run() -> int:\n    return 1\n")
    assert feature_problems(tmp_path) == ["scripts/newfeature: no AGENTS.md"]
    (bare / "AGENTS.md").write_text("Public names: `run`, `missing_name`.\n")
    assert feature_problems(tmp_path) == [
        "scripts/newfeature: no tests beside the code",
        "scripts/newfeature: public name missing_name not found",
    ]


def test_feature_guard_skips_planned_names_but_still_requires_public_ones(tmp_path: Path) -> None:
    folder = tmp_path / "scripts/feature"
    folder.mkdir(parents=True)
    (folder / "logic.py").write_text("def run() -> int:\n    return 1\n")
    (folder / "test_logic.py").write_text("")
    (folder / "AGENTS.md").write_text("Public names: `run`. Planned: `later`, `soon`.\n")
    assert feature_problems(tmp_path) == []
    (folder / "AGENTS.md").write_text("Public names: `run`, `gone`. Planned: `later`.\n")
    assert feature_problems(tmp_path) == ["scripts/feature: public name gone not found"]


@needs_market
def test_working_rules_load_always_and_cover_the_four_principles() -> None:
    """The house-rules plugin owns working.md; its SessionStart hook adds it to the context of every session."""
    text = (_plugin_dir("house-rules") / "rules/working.md").read_text()
    assert not text.startswith("---")
    headings = ("Code before model", "Test outcomes, not code", "Determinism", "Evidence")
    for heading in headings:
        assert heading in text, heading
    p = subprocess.run(
        [sys.executable, str(_plugin_dir("house-rules") / "scripts/session_rules.py")],
        input="{}",
        capture_output=True,
        text=True,
        check=True,
    )
    loaded = json.loads(p.stdout)["hookSpecificOutput"]
    assert loaded["hookEventName"] == "SessionStart"
    for heading in headings:
        assert heading in loaded["additionalContext"], heading
    agents = (ROOT / "AGENTS.md").read_text()
    assert "Code before model" in agents and "house-rules" in agents


def test_agents_carry_the_outcome_and_determinism_duties() -> None:
    tester = (ROOT / ".claude/agents/tester.md").read_text()
    reviewer = (ROOT / ".claude/agents/reviewer.md").read_text()
    assert "Outcome first" in tester and "make lint-tests" in tester and "Prove it bites" in tester
    assert "Code before model" in reviewer and "Determinism" in reviewer and '"evidence"' in reviewer


def test_make_targets_named_in_agents_md_exist() -> None:
    targets = set(re.findall(r"^([a-z-]+):", (ROOT / "Makefile").read_text(), re.M))
    named = set(re.findall(r"`make ([a-z-]+)", (ROOT / "AGENTS.md").read_text()))
    assert named and named <= targets, named - targets


def test_check_gate_includes_privacy_regulation_and_skill_checks() -> None:
    mk = (ROOT / "Makefile").read_text()
    gate = re.search(r"^check: (.*?) ##", mk, re.M)
    assert gate and {"pii-scan", "secrets", "skills-lint", "test"} <= set(gate.group(1).split())
    assert "regcheck REG=all APP=all" in mk


def test_env_is_ignored_and_linked_not_copied() -> None:
    assert ".env" in (ROOT / ".gitignore").read_text().splitlines()
    env = ROOT / ".env"
    assert not env.exists() or env.is_symlink()


@pytest.mark.claude
def test_real_claude_cli_never_sends_a_pii_prompt_to_the_model() -> None:
    """Opt-in (make test-claude): the pii-guard plugin's UserPromptSubmit hook stops the prompt; no turn, no cost."""
    import shutil

    if not shutil.which("claude"):
        pytest.skip("claude CLI not installed")
    email = "a.person" + "@example.se"
    p = subprocess.run(
        ["claude", "-p", f"Summarise: patient mail {email}", "--output-format", "json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    result = json.loads(p.stdout[p.stdout.index("{") :])
    assert result["num_turns"] == 0 and result["total_cost_usd"] == 0
