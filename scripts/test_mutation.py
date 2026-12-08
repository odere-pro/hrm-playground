"""Tests for the mutation score gate. A fake runner stands in for mutmut, so no mutant runs."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from scripts import mutation

pytestmark = pytest.mark.req("H-A3")

ROOT = Path(__file__).resolve().parents[1]
TODAY = date(2026, 12, 8)
DIFF = "--- a.py\n+++ a.py\n@@ -1 +1 @@\n-    flag = False\n+    flag = True\n"


def make_repo(tmp_path: Path, threshold: int, target: int = 90) -> Path:
    (tmp_path / "regkit.toml").write_text(f"[mutation]\nthreshold = {threshold}\ntarget = {target}\n")
    (tmp_path / "models.yaml").write_text("roles: {}\n")
    app = tmp_path / "referral-check"
    (app / "docs").mkdir(parents=True)
    (app / "pyproject.toml").write_text("[tool.mutmut]\nsource_paths = []\n")
    return tmp_path


def fake_runner(root: Path, killed: int, survived: int) -> mutation.Runner:
    def run(args: list[str], cwd: Path) -> str:
        if args[0] == "export-cicd-stats":
            stats = root / mutation.STAGE / cwd.name
            stats.mkdir(parents=True, exist_ok=True)
            (stats / mutation.STATS_NAME).write_text(json.dumps({"killed": killed, "survived": survived}))
        if args[0] == "results":
            return "".join(f"    refcheck.rules.x_f__mutmut_{n}: survived\n" for n in range(survived))
        if args[0] == "show":
            return DIFF
        return ""

    return run


def test_score_below_the_threshold_exits_1(tmp_path: Path) -> None:
    root = make_repo(tmp_path, threshold=80)
    code = mutation.mutate(root, "referral-check", TODAY, fake_runner(root, killed=7, survived=3))
    assert code == 1


def test_score_at_the_threshold_exits_0(tmp_path: Path) -> None:
    root = make_repo(tmp_path, threshold=80)
    code = mutation.mutate(root, "referral-check", TODAY, fake_runner(root, killed=8, survived=2))
    assert code == 0


def test_threshold_from_regkit_toml_changes_the_exit_code(tmp_path: Path) -> None:
    codes = []
    for name, threshold in (("low", 70), ("high", 90)):
        folder = tmp_path / name
        folder.mkdir()
        root = make_repo(folder, threshold=threshold)
        codes.append(mutation.mutate(root, "referral-check", TODAY, fake_runner(root, killed=8, survived=2)))
    assert codes == [0, 1]


def test_the_target_is_reported_and_never_sets_the_exit_code(tmp_path: Path) -> None:
    root = make_repo(tmp_path, threshold=80, target=100)
    code = mutation.mutate(root, "referral-check", TODAY, fake_runner(root, killed=9, survived=1))
    assert code == 0
    assert "not met" in (root / "referral-check/docs/mutation.md").read_text()


def test_report_holds_score_date_and_one_line_per_survivor(tmp_path: Path) -> None:
    root = make_repo(tmp_path, threshold=80)
    mutation.mutate(root, "referral-check", TODAY, fake_runner(root, killed=8, survived=2))
    report = (root / "referral-check/docs/mutation.md").read_text()
    assert "80.0 percent" in report
    assert "2026-12-08" in report
    assert len([ln for ln in report.splitlines() if ln.startswith("- `refcheck.")]) == 2
    assert "`flag = False` became `flag = True`" in report


def test_missing_mutation_section_is_a_config_error(tmp_path: Path) -> None:
    (tmp_path / "regkit.toml").write_text("[slice]\nlines = 1\n")
    with pytest.raises(mutation.MutationError):
        mutation.load_thresholds(tmp_path)


def test_threshold_out_of_range_is_a_config_error(tmp_path: Path) -> None:
    (tmp_path / "regkit.toml").write_text("[mutation]\nthreshold = 120\ntarget = 90\n")
    with pytest.raises(mutation.MutationError):
        mutation.load_thresholds(tmp_path)


def test_app_without_mutmut_config_exits_2(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = make_repo(tmp_path, threshold=80)
    (root / "referral-check/pyproject.toml").write_text("[project]\n")
    assert mutation.main(["--app", "referral-check", "--root", str(root)]) == 2
    assert "no [tool.mutmut]" in capsys.readouterr().err


def test_repo_config_has_the_agreed_limits() -> None:
    limits = mutation.load_thresholds(ROOT)
    assert (limits.threshold, limits.target) == (80.0, 90.0)


def test_make_check_does_not_run_the_mutate_target() -> None:
    makefile = (ROOT / "Makefile").read_text()
    check_line = next(ln for ln in makefile.splitlines() if ln.startswith("check:"))
    recipe = makefile.split(check_line, 1)[1].split("\n\n", 1)[0]
    assert "mutate" not in check_line.split("##")[0]
    assert "mutate" not in recipe
    assert any(ln.startswith("mutate:") for ln in makefile.splitlines())


def test_mutmut_is_a_dev_dependency() -> None:
    assert '"mutmut' in (ROOT / "pyproject.toml").read_text()


def test_mutmut_is_in_the_lock_file() -> None:
    import tomllib

    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    assert "mutmut" in {package["name"] for package in lock["package"]}


def test_setup_installs_from_the_lock() -> None:
    makefile = (ROOT / "Makefile").read_text()
    recipe = makefile.split("\nsetup:", 1)[1].split("\n\n", 1)[0]
    assert "uv sync --frozen" in recipe


def test_the_gate_runs_with_the_network_closed(tmp_path: Path) -> None:
    import socket

    from pytest_socket import SocketBlockedError, disable_socket, enable_socket

    root = make_repo(tmp_path, threshold=80)
    disable_socket()
    try:
        with pytest.raises(SocketBlockedError):
            socket.socket()
        assert mutation.mutate(root, "referral-check", date(2026, 1, 1), fake_runner(root, 9, 1)) == 0
    finally:
        enable_socket()
