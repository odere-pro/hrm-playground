"""Tests for check_docs, doctor and export_rewrite."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

from scripts import check_docs, doctor, export_rewrite

pytestmark = pytest.mark.req("SH-SCRIPTS")


def test_check_docs_finds_broken_link_and_fence(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text("[ok](b.md) [bad](missing.md) [web](https://x.y)\n```\n[skip](nope.md)\n```\n")
    (tmp_path / "b.md").write_text("```\nopen\n")
    problems = [p for f in check_docs.md_files(tmp_path) for p in check_docs.check_file(f, tmp_path)]
    assert any("broken link missing.md" in p for p in problems)
    assert any("unclosed code fence" in p for p in problems)
    assert not any("nope.md" in p for p in problems)
    assert check_docs.main(["--root", str(tmp_path)]) == 1


def test_check_docs_skips_links_into_an_app_the_export_leaves_out(tmp_path: Path) -> None:
    (tmp_path / "regkit.toml").write_text('[project]\napps = ["referral-check"]\n')
    (tmp_path / "referral-check").mkdir()
    (tmp_path / "a.md").write_text("[gone](ticket-radar/AGENTS.md) [here](referral-check/missing.md)\n")
    problems = check_docs.check_file(tmp_path / "a.md", tmp_path)
    assert problems == ["a.md:1: broken link referral-check/missing.md"]


def test_doctor_reports_names_not_values() -> None:
    out, ok = doctor.lines({"ROUTER_API_KEY": "secret-value"}, {"gemma4:e4b-mlx"}, lambda t: "/bin/" + t)
    text = "\n".join(out)
    assert ok and "secret-value" not in text and "ROUTER_API_KEY set" in text
    out, ok = doctor.lines({}, None, lambda t: None)
    assert not ok and any("not reachable" in line for line in out)


def test_doctor_reads_needed_models_and_handles_no_server() -> None:
    assert "gemma4:e4b-mlx" in doctor.needed_local_models()
    assert doctor.local_models(lambda url: b'{"models": [{"name": "m"}]}') == {"m"}

    def down(url: str) -> bytes:
        raise OSError("refused")

    assert doctor.local_models(down) is None


def test_doctor_calls_a_tool_that_does_not_run_missing() -> None:
    assert doctor.usable("git") is not None
    assert doctor.usable("no-such-tool-xyz") is None
    assert doctor.usable("false") is None


def test_doctor_accepts_a_version_line_with_any_exit_and_rejects_a_missing_interpreter(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ok, broken = tmp_path / "ok-tool", tmp_path / "broken-tool"
    ok.write_text("#!/bin/sh\necho 'ok-tool v1.2.3'\nexit 1\n")
    broken.write_text("#!/no/such/interpreter\necho v1\n")
    for f in (ok, broken):
        f.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path))
    assert doctor.usable("ok-tool") == str(ok)
    assert doctor.usable("broken-tool") is None


def test_export_rewrite_keeps_one_app_and_vendors_regkit(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    for rel in ("pyproject.toml", "shared/pyproject.toml", "regkit.toml", "Makefile"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text((root / rel).read_text())
    assert export_rewrite.main(["--dest", str(tmp_path), "--app", "referral-check"]) == 0
    top = tomllib.loads((tmp_path / "pyproject.toml").read_text())
    assert top["tool"]["uv"]["workspace"]["members"] == ["shared", "referral-check"]
    assert top["project"]["dependencies"] == ["caseshared", "refcheck"]
    assert top["tool"]["uv"]["sources"]["regkit"]["path"] == "vendor/regkit-claude-marketplace"
    assert "radar" not in top["tool"]["uv"]["sources"]
    assert not any("ticket-radar" in p for p in top["tool"]["mypy"]["files"])
    shared = tomllib.loads((tmp_path / "shared/pyproject.toml").read_text())
    assert shared["tool"]["uv"]["sources"]["regkit"]["path"] == "../vendor/regkit-claude-marketplace"
    kit = tomllib.loads((tmp_path / "regkit.toml").read_text())
    assert kit["project"]["apps"] == ["referral-check"] and "vendor" in kit["lints"]["skip"]
    make = (tmp_path / "Makefile").read_text()
    assert "label-check APP=ticket-radar" not in make and "\nexport:" in make


def test_regkit_installs_from_a_pinned_git_commit_not_a_sibling_folder() -> None:
    root = Path(__file__).resolve().parents[1]
    for rel in ("pyproject.toml", "shared/pyproject.toml"):
        source = tomllib.loads((root / rel).read_text())["tool"]["uv"]["sources"]["regkit"]
        assert source["git"].startswith("https://github.com/")
        assert len(source["rev"]) == 40 and "path" not in source
