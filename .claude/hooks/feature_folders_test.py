"""Each code folder holds context and tests (ADR 0006); the guard that checks it catches bare folders."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from devkit_config import apps

pytestmark = pytest.mark.req("SH-HARNESS")
ROOT = Path(__file__).resolve().parents[2]
APPS = tuple(apps(ROOT))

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
