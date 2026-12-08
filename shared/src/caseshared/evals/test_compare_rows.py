"""COMPARE.md rows: the rules-only baseline, runs that cannot be compared, the spread between runs, degraded calls."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from caseshared.evals.calls import CallStat, Traced
from caseshared.evals.cases import Case
from caseshared.evals.compare import main as compare_main
from caseshared.evals.compare_table import render
from caseshared.evals.test_compare import BARS, CHOICE, LOCAL, ROUTER, _eval, _summary, model_selection
from caseshared.evals.test_runner import APP, _write_app
from caseshared.gateway.select import Selection

pytestmark = pytest.mark.req("SH-EVAL")
WRONG: dict[str, dict[str, dict[str, str]]] = {"now": {}}
ROUTER_FILE = "metrics.openrouter-mistral-small-2603.json"


async def answer(case: Case) -> object:
    ref = CHOICE["now"].ref
    output = {**case.expected, **WRONG["now"].get(case.id, {})}
    return Traced(output, (CallStat(ref, 400, 100, 9000, degraded=case.id == "c1"),))


async def rules_only(case: Case) -> object:
    return {key: "missing" for key in case.expected}


__all__ = ["model_selection"]


def _run(root: Path, monkeypatch: pytest.MonkeyPatch, choice: Selection, *extra: str) -> int:
    baseline = ["--baseline", f"{__name__}:rules_only"]
    return _eval(root, monkeypatch, choice, *baseline, *extra, task=f"{__name__}:answer")


def _compare(root: Path, eval_dir: Path) -> list[str]:
    assert compare_main(["--app", APP, "--root", str(root)]) == 0
    return (eval_dir / "COMPARE.md").read_text(encoding="utf-8").splitlines()


def _row(lines: list[str], label: str) -> str:
    return next(line for line in lines if line.startswith(f"| {label} "))


def test_the_summary_holds_the_baseline_digests_and_sample_flag(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    _run(tmp_path, monkeypatch, LOCAL)
    data = _summary(eval_dir, "metrics.json")
    assert data["sample"] is False
    digests = data["digests"]
    assert isinstance(digests, dict) and set(digests) >= {"cases.yaml", "thresholds.yaml", "test.sha256"}
    baseline = data["baseline"]
    assert isinstance(baseline, dict) and baseline["elements"]["hits"] == 6


def test_the_rules_only_baseline_is_the_first_row(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    _run(tmp_path, monkeypatch, LOCAL)
    _run(tmp_path, monkeypatch, ROUTER)
    rows = [line for line in _compare(tmp_path, eval_dir) if line.startswith("| ") and "---" not in line][1:]
    assert rows[0].startswith("| rules-only ")
    assert "6 of 12 (0.500) PASS" in rows[0]


def test_degraded_calls_are_counted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    _run(tmp_path, monkeypatch, LOCAL)
    lines = _compare(tmp_path, eval_dir)
    assert any("| Degraded |" in line for line in lines)
    assert "| 2 of 6 |" in _row(lines, f"`{LOCAL.ref}`")


def test_a_run_on_other_cases_is_not_comparable(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    _run(tmp_path, monkeypatch, LOCAL)
    _run(tmp_path, monkeypatch, ROUTER)
    data = _summary(eval_dir, ROUTER_FILE)
    digests = data["digests"]
    assert isinstance(digests, dict)
    data["digests"] = {**digests, "cases.yaml": "0" * 64}
    (eval_dir / ROUTER_FILE).write_text(json.dumps(data), encoding="utf-8")
    row = _row(_compare(tmp_path, eval_dir), f"`{ROUTER.ref}`")
    assert "not comparable (cases.yaml)" in row
    assert "PASS" not in row and "FAIL" not in row


def test_a_run_with_another_prompt_or_run_count_is_not_comparable(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    _run(tmp_path, monkeypatch, LOCAL)
    _run(tmp_path, monkeypatch, ROUTER, "--runs", "1")
    assert "not comparable (runs)" in _row(_compare(tmp_path, eval_dir), f"`{ROUTER.ref}`")


def test_the_spread_between_runs_of_one_model_is_shown(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    _run(tmp_path, monkeypatch, LOCAL)
    monkeypatch.setitem(WRONG, "now", {"c3": {"ecg": "present"}})
    _run(tmp_path, monkeypatch, LOCAL)
    history = (eval_dir / "metrics.history.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(history) == 2
    lines = _compare(tmp_path, eval_dir)
    spread = lines[lines.index("## Spread between runs") :]
    row = _row(spread, f"`{LOCAL.ref}`")
    assert "| 2 |" in row and "0.833 to 1.000" in row


def test_a_summary_of_another_version_stops_compare(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    _run(tmp_path, monkeypatch, LOCAL)
    data = _summary(eval_dir, "metrics.json")
    (eval_dir / "metrics.json").write_text(json.dumps({**data, "version": 99}), encoding="utf-8")
    assert compare_main(["--app", APP, "--root", str(tmp_path)]) == 2
    assert "metrics.json" in capsys.readouterr().err


def test_a_metric_with_no_items_is_shown_as_not_measured() -> None:
    empty = {"value": 0.0, "hits": 0, "total": 0, "status": "FAIL", "target": ">= 1"}
    row = {"model": LOCAL.ref, "runs": 5, "digests": {}, "metrics": {"quotes": {**empty, "status": "PASS"}}}
    lines = render(APP, [{**row, "baseline": {"quotes": empty}}], []).splitlines()
    baseline = _row(lines, "rules-only")
    assert "0 of 0 (not measured)" in baseline and "FAIL" not in baseline
