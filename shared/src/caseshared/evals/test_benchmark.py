"""The benchmark ranks every model's last eval run in one scoreboard inside a doc, between two markers."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from caseshared.evals.benchmark import END, START
from caseshared.evals.benchmark import main as benchmark_main
from caseshared.evals.test_compare import BARS, LOCAL, QWEN, ROUTER, _eval, _summary
from caseshared.evals.test_runner import APP, _write_app

pytestmark = pytest.mark.req("SH-EVAL")
DOC = "# Models\n\nIntro text.\n\n" + START + "\nold\n" + END + "\n\nOutro text.\n"


def _doc(root: Path, text: str = DOC) -> Path:
    path = root / "bench.md"
    path.write_text(text, encoding="utf-8")
    return path


def _run(root: Path, doc: Path) -> int:
    return benchmark_main(["--app", APP, "--root", str(root), "--doc", str(doc)])


def _rows(doc: Path) -> list[str]:
    block = doc.read_text(encoding="utf-8").split(START)[1].split(END)[0]
    return [line for line in block.splitlines() if line.startswith("| ") and "---" not in line][1:]


def test_models_are_ranked_passes_first_and_the_rest_of_the_doc_is_kept(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _write_app(tmp_path, BARS, sample=False)
    for choice in (ROUTER, LOCAL):
        _eval(tmp_path, monkeypatch, choice)
    doc = _doc(tmp_path)
    assert _run(tmp_path, doc) == 0
    rows = _rows(doc)
    assert [row.split("|")[2].strip() for row in rows] == [f"`{LOCAL.ref}`", f"`{ROUTER.ref}`"]
    assert "| Pass |" in rows[0] and "| Fail |" in rows[1]
    assert "| 2 of 3 |" in rows[1]
    text = doc.read_text(encoding="utf-8")
    assert text.startswith("# Models\n\nIntro text.") and text.endswith("Outro text.\n") and "old" not in text


def test_a_run_whose_calls_mostly_failed_could_not_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    _eval(tmp_path, monkeypatch, QWEN)
    path = eval_dir / "metrics.local-qwen3.5-4b.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps({**data, "calls": {**data["calls"], "degraded": data["calls"]["n"]}}), encoding="utf-8")
    doc = _doc(tmp_path)
    assert _run(tmp_path, doc) == 0
    assert "| Could not run |" in _rows(doc)[0]


def test_cost_is_shown_per_1000_referrals(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    _eval(tmp_path, monkeypatch, LOCAL)
    path = eval_dir / "metrics.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps({**data, "calls": {**data["calls"], "usd_per_call": 0.000126}}), encoding="utf-8")
    doc = _doc(tmp_path)
    assert _run(tmp_path, doc) == 0
    assert "| $0.13 |" in _rows(doc)[0]


def test_a_doc_without_markers_stops(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _write_app(tmp_path, BARS, sample=False)
    _eval(tmp_path, monkeypatch, LOCAL)
    doc = _doc(tmp_path, "# No markers\n")
    assert _run(tmp_path, doc) == 2
    assert doc.read_text(encoding="utf-8") == "# No markers\n"


def test_a_csv_holds_every_model_in_rank_order(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _write_app(tmp_path, BARS, sample=False)
    for choice in (ROUTER, LOCAL):
        _eval(tmp_path, monkeypatch, choice)
    doc, table = _doc(tmp_path), tmp_path / "bench.csv"
    assert benchmark_main(["--app", APP, "--root", str(tmp_path), "--doc", str(doc), "--csv", str(table)]) == 0
    rows = list(csv.DictReader(table.open(encoding="utf-8")))
    assert [r["model"] for r in rows] == [LOCAL.ref, ROUTER.ref]
    assert (rows[0]["rank"], rows[0]["verdict"], rows[1]["stable_cases"], rows[1]["cases"]) == ("1", "Pass", "2", "3")
    assert rows[1]["p95_ms"] == "2000.0" and rows[0]["calls"] == "6"


def test_a_summary_of_another_version_stops_the_benchmark_and_names_the_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    _eval(tmp_path, monkeypatch, LOCAL)
    data = _summary(eval_dir, "metrics.json")
    (eval_dir / "metrics.json").write_text(json.dumps({**data, "version": 99}), encoding="utf-8")
    assert _run(tmp_path, _doc(tmp_path)) == 2
    err = capsys.readouterr().err
    assert "not a summary of the supported version" in err and "metrics.json" in err
