"""The harness is wired as designed: local hooks, the agentic-dev-kit plugins, deny rules, layers, gates."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from devkit_config import apps

pytestmark = pytest.mark.req("SH-HARNESS")
ROOT = Path(__file__).resolve().parents[2]
SETTINGS = json.loads((ROOT / ".claude/settings.json").read_text())
MARKET = "agentic-dev-kit"
MARKETS = SETTINGS.get("extraKnownMarketplaces", {})
PATCHED = MARKET in MARKETS
PLUGIN_DIR_FROM_SETTINGS = Path(MARKETS.get(MARKET, {}).get("source", {}).get("path", "/nonexistent"))
KIT_DIR = PLUGIN_DIR_FROM_SETTINGS
needs_market = pytest.mark.skipif(not (KIT_DIR / "plugins").is_dir(), reason="no agentic-dev-kit checkout")
needs_patch = pytest.mark.skipif(not PATCHED, reason="owner runs out/apply_settings_patch_kit.py")
APPS = tuple(apps(ROOT))
PLUGINS = ("pii-guard", "reg-check", "house-rules", "work-log", "gateway-guard", "eval-kit", "team-build")
LOCAL_SKILLS = {"export", "port-step", "compliance-review"}
LOCAL_AGENTS = {"compliance-officer.md"}
LOCAL_RULES = {"evals.md", "privacy.md", "python.md", "regulations.md", "subtly-wrong.md"}
MOVED_HOOKS = ("gateway_guard.py", "command_guard.py", "approval_guard.py")


def _hooks(config: dict[str, Any], event: str) -> list[tuple[str, str]]:
    return [(g.get("matcher", ""), h["command"]) for g in config["hooks"].get(event, []) for h in g["hooks"]]


def _plugin_dir(plugin: str) -> Path:
    return KIT_DIR / "plugins" / plugin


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


@needs_patch
def test_every_hook_command_points_to_an_existing_script() -> None:
    for event in SETTINGS["hooks"]:
        for _, cmd in _hooks(SETTINGS, event):
            script = re.search(r"\.claude/hooks/([\w_]+\.py)", cmd)
            assert script and (ROOT / ".claude/hooks" / script.group(1)).is_file(), cmd


@needs_patch
@pytest.mark.parametrize("plugin", PLUGINS)
def test_settings_enable_each_kit_plugin(plugin: str) -> None:
    assert SETTINGS["enabledPlugins"].get(f"{plugin}@{MARKET}") is True


@needs_patch
def test_settings_declare_the_marketplace_as_a_directory() -> None:
    assert MARKETS[MARKET]["source"]["source"] == "directory"


@needs_patch
@pytest.mark.parametrize("script", MOVED_HOOKS)
def test_settings_no_longer_wire_the_hooks_that_moved_to_the_kit(script: str) -> None:
    commands = [cmd for event in SETTINGS["hooks"] for _, cmd in _hooks(SETTINGS, event)]
    assert not [c for c in commands if c.endswith(script)]


@needs_market
def test_marketplace_directory_exists_and_lists_the_seven_plugins() -> None:
    listing = json.loads((KIT_DIR / ".claude-plugin/marketplace.json").read_text())
    assert listing["name"] == MARKET
    sources = {p["name"]: p["source"] for p in listing["plugins"]}
    assert set(PLUGINS) <= set(sources)
    for plugin in PLUGINS:
        assert (KIT_DIR / sources[plugin]).resolve() == _plugin_dir(plugin).resolve()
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
        ("work-log", "PreToolUse", "approval_guard.py", ["Write", "Edit", "MultiEdit"]),
        ("gateway-guard", "PreToolUse", "gateway_guard.py", ["Write", "Edit", "MultiEdit"]),
        ("gateway-guard", "PreToolUse", "command_guard.py", ["Bash"]),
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
@pytest.mark.parametrize("plugin", ["pii-guard", "house-rules", "work-log", "gateway-guard"])
def test_every_plugin_hook_command_points_to_an_existing_script(plugin: str) -> None:
    config = _plugin_config(plugin)
    commands = [cmd for event in config["hooks"] for _, cmd in _hooks(config, event)]
    assert commands
    for cmd in commands:
        script = re.search(r'"\$\{CLAUDE_PLUGIN_ROOT\}/([\w/]+\.py)"', cmd)
        assert script and (_plugin_dir(plugin) / script.group(1)).is_file(), cmd


@pytest.mark.parametrize(
    "rule",
    [
        "Read(**/.env)",
        "Read(~/Git/.env)",
        "Bash(curl *)",
        "Bash(wget *)",
        "Bash(git push*)",
        "Edit(.claude/settings.json)",
    ],
)
def test_deny_rules_hold(rule: str) -> None:
    assert rule in SETTINGS["permissions"]["deny"]


def test_claude_md_imports_agents_md_and_layers_exist() -> None:
    assert (ROOT / "CLAUDE.md").read_text().startswith("@AGENTS.md")
    assert APPS
    for layer in ("AGENTS.md", "shared/AGENTS.md", *(f"{app}/AGENTS.md" for app in APPS)):
        assert (ROOT / layer).is_file(), layer


def test_local_rules_skills_and_agents_are_the_project_ones_and_the_rest_comes_from_plugins() -> None:
    rules = {p.name: p.read_text() for p in (ROOT / ".claude/rules").glob("*.md")}
    assert set(rules) == LOCAL_RULES
    for name, text in rules.items():
        assert text.startswith("---\npaths:"), name
    skills = {p.parent.name for p in (ROOT / ".claude/skills").glob("*/SKILL.md")}
    assert skills == LOCAL_SKILLS
    assert {p.name for p in (ROOT / ".claude/skills").iterdir() if p.is_dir()} == LOCAL_SKILLS
    assert {p.name for p in (ROOT / ".claude/agents").glob("*.md")} == LOCAL_AGENTS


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


@needs_market
def test_kit_agents_carry_the_outcome_and_determinism_duties() -> None:
    agents = _plugin_dir("house-rules") / "agents"
    tester = (agents / "tester.md").read_text()
    reviewer = (agents / "reviewer.md").read_text()
    assert "outcome test" in tester and "Code before model" in reviewer and "eterminism" in reviewer


def test_the_compliance_officer_reads_the_case_red_lines() -> None:
    officer = (ROOT / ".claude/agents/compliance-officer.md").read_text()
    lines = (ROOT / "referral-check/spec/red-lines.yaml").read_text()
    assert "spec/red-lines.yaml" in officer
    assert [f"CL-{n}" for n in range(1, 10)] == re.findall(r"id: (CL-\d+)", lines)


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
