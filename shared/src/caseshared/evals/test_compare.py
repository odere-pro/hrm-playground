"""Each eval run writes a summary per model; `compare` puts the summaries of all models in one table."""

from __future__ import annotations

import itertools
import json
import re
from pathlib import Path

import pytest

from caseshared.evals.calls import CallStat, Traced
from caseshared.evals.cases import Case
from caseshared.evals.compare import main as compare_main
from caseshared.evals.run import main as run_main
from caseshared.evals.test_runner import APP, NOW, _write_app
from caseshared.gateway.select import Selection

pytestmark = pytest.mark.req("SH-EVAL")

LOCAL = Selection("local/gemma4:e4b-mlx", "local")
QWEN = Selection("local/qwen3.5:4b", "local", default=False)
ROUTER = Selection("openrouter/mistral-small-2603", "openrouter", default=False)
CHOICE: dict[str, Selection] = {"now": LOCAL}
WRONG_FOR = {"openrouter/mistral-small-2603": {"c3": {"ecg": "present"}}}
BARS: dict[str, object] = {"pass_k": {"min": 0.9, "req": "R-M5"}, "elements": {"min": 0.5, "req": "R-M5"}}
SUMMARY_KEYS = {"schema", "version", "app", "model", "route", "prompt_version", "date", "runs", "cases", "result"}


def model_selection() -> Selection:
    return CHOICE["now"]


async def answer(case: Case) -> object:
    ref = CHOICE["now"].ref
    output = {**case.expected, **WRONG_FOR.get(ref, {}).get(case.id, {})}
    return Traced(output, (CallStat(ref, 400, 100, 2000 if ref.startswith("openrouter") else 8000),))


def _eval(
    root: Path, monkeypatch: pytest.MonkeyPatch, choice: Selection, *extra: str, task: str = f"{__name__}:answer"
) -> int:
    monkeypatch.setitem(CHOICE, "now", choice)
    argv = ["--app", APP, "--root", str(root), "--task", task, "--runs", "2", *extra]
    ticks = itertools.count()
    return run_main(argv, now=NOW, timer=lambda: float(next(ticks)))


def _summary(eval_dir: Path, name: str) -> dict[str, object]:
    data: dict[str, object] = json.loads((eval_dir / name).read_text(encoding="utf-8"))
    return data


def test_each_model_writes_its_own_summary(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    assert _eval(tmp_path, monkeypatch, LOCAL) == 0
    assert _eval(tmp_path, monkeypatch, ROUTER) == 1
    local = _summary(eval_dir, "metrics.json")
    router = _summary(eval_dir, "metrics.openrouter-mistral-small-2603.json")
    assert (local["model"], local["route"], local["result"]) == (LOCAL.ref, "local", "PASS")
    assert (router["model"], router["route"], router["result"]) == (ROUTER.ref, "openrouter", "FAIL")
    assert set(local) >= SUMMARY_KEYS
    metrics = router["metrics"]
    assert isinstance(metrics, dict)
    assert metrics["pass_k"]["status"] == "FAIL" and metrics["pass_k"]["target"] == ">= 0.9"
    expected = {"value": round(5 / 6, 6), "hits": 10, "total": 12, "status": "PASS", "target": ">= 0.5"}
    assert metrics["elements"] == expected
    calls = router["calls"]
    assert isinstance(calls, dict)
    assert (calls["n"], calls["degraded"], calls["p95_ms"]) == (6, 0, 2000.0)


def test_compare_puts_every_model_in_one_table(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    for choice in (ROUTER, QWEN, LOCAL):
        _eval(tmp_path, monkeypatch, choice)
    assert compare_main(["--app", APP, "--root", str(tmp_path)]) == 0
    text = (eval_dir / "COMPARE.md").read_text(encoding="utf-8")
    main_table = text.split("## Spread between runs")[0]
    rows = [line for line in main_table.splitlines() if line.startswith("| `")]
    assert [row.split("|")[1].strip() for row in rows] == [f"`{LOCAL.ref}`", f"`{QWEN.ref}`", f"`{ROUTER.ref}`"]
    assert "| elements >= 0.5 |" in text and "| pass_k >= 0.9 |" in text
    assert "1.000 PASS" in rows[0] and "FAIL" in rows[2]
    assert "8000 ms" in rows[0] and "2000 ms" in rows[2]
    assert "COMPARE.md" in capsys.readouterr().out


def test_compare_leaves_out_sample_runs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    eval_dir = _write_app(tmp_path, BARS)
    _eval(tmp_path, monkeypatch, LOCAL)
    assert (eval_dir / "metrics.sample.json").exists()
    assert compare_main(["--app", APP, "--root", str(tmp_path)]) == 2
    assert not (eval_dir / "COMPARE.md").exists()


def test_compare_without_summaries_stops(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    assert compare_main(["--app", APP, "--root", str(tmp_path)]) == 2
    assert "make eval" in capsys.readouterr().err
    assert not (eval_dir / "COMPARE.md").exists()


def test_a_broken_summary_is_named_without_its_content(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    _eval(tmp_path, monkeypatch, LOCAL)
    (eval_dir / "metrics.local-qwen3.5-4b.json").write_text("not json secret-word", encoding="utf-8")
    assert compare_main(["--app", APP, "--root", str(tmp_path)]) == 2
    err = capsys.readouterr().err
    assert "metrics.local-qwen3.5-4b.json" in err and "secret-word" not in err


def test_summary_numbers_are_rounded_so_no_long_digit_runs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    _eval(tmp_path, monkeypatch, ROUTER)
    history = (eval_dir / "metrics.history.jsonl").read_text(encoding="utf-8").splitlines()
    summary = json.dumps(_summary(eval_dir, "metrics.openrouter-mistral-small-2603.json"))
    for line in [*history, summary]:
        data = json.loads(line)
        data.pop("digests")
        assert not re.search(r"\d{7,}", json.dumps(data))


async def two_models(case: Case) -> object:
    ref = "openrouter/gemma-4-26b-a4b-parasail" if case.id == "c1" else LOCAL.ref
    return Traced(dict(case.expected), (CallStat(ref, 400, 100, 1000 if case.id == "c1" else 3000),))


def test_a_run_answered_by_two_models_still_reports_latency_and_cost(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    eval_dir = _write_app(tmp_path, BARS, sample=False)
    _eval(tmp_path, monkeypatch, ROUTER, task=f"{__name__}:two_models")
    calls = _summary(eval_dir, "metrics.openrouter-mistral-small-2603.json")["calls"]
    assert isinstance(calls, dict)
    assert (calls["n"], calls["p50_ms"], calls["p95_ms"]) == (6, 3000.0, 3000.0)
