"""The report names the model that the task module selected; another model gets its own files."""

from __future__ import annotations

import itertools
from pathlib import Path

import pytest

from caseshared.evals.cases import Case
from caseshared.evals.run import main as run_main
from caseshared.evals.test_runner import APP, NOW, _results, _write_app
from caseshared.gateway.select import Selection, SelectionError

pytestmark = pytest.mark.req("SH-EVAL")

PRIMARY = Selection("local/gemma4:e4b-mlx", "local")
ROUTER = Selection("openrouter/mistral-small-2603", "openrouter", default=False)
FELL_BACK = Selection("local/gemma4:e4b-mlx", "local", True, "ROUTER_API_KEY not set")
CHOICE: dict[str, Selection | Exception] = {"now": PRIMARY}


def model_selection() -> Selection:
    choice = CHOICE["now"]
    if isinstance(choice, Exception):
        raise choice
    return choice


async def right(case: Case) -> object:
    return dict(case.expected)


def _run(root: Path, monkeypatch: pytest.MonkeyPatch, choice: Selection | Exception, *extra: str) -> int:
    monkeypatch.setitem(CHOICE, "now", choice)
    argv = ["--app", APP, "--root", str(root), "--task", f"{__name__}:right", "--runs", "1", *extra]
    ticks = itertools.count()
    return run_main(argv, now=NOW, timer=lambda: float(next(ticks)))


def test_the_report_names_the_selected_model_and_route(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    eval_dir = _write_app(tmp_path, sample=False)
    assert _run(tmp_path, monkeypatch, PRIMARY) == 0
    text = _results(eval_dir, "RESULTS.md")
    assert "- Model: local/gemma4:e4b-mlx" in text and "- Route: local" in text
    assert (eval_dir / "calls.jsonl").exists()


def test_a_matching_label_is_accepted(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    eval_dir = _write_app(tmp_path, sample=False)
    assert _run(tmp_path, monkeypatch, PRIMARY, "--model", PRIMARY.ref, "--route", "local") == 0
    assert "- Model: local/gemma4:e4b-mlx" in _results(eval_dir, "RESULTS.md")


@pytest.mark.parametrize("label", [["--model", "openrouter/mistral-small-2603"], ["--route", "openrouter"]])
def test_a_label_that_differs_from_the_selection_stops_the_eval(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], label: list[str]
) -> None:
    eval_dir = _write_app(tmp_path, sample=False)
    assert _run(tmp_path, monkeypatch, PRIMARY, *label) == 2
    assert label[1] in capsys.readouterr().err
    assert not (eval_dir / "RESULTS.md").exists()


def test_a_missing_key_stops_the_eval(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    eval_dir = _write_app(tmp_path, sample=False)
    assert _run(tmp_path, monkeypatch, FELL_BACK) == 2
    assert "ROUTER_API_KEY not set" in capsys.readouterr().err
    assert not list(eval_dir.glob("RESULTS*.md"))


def test_an_unknown_model_stops_the_eval(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    eval_dir = _write_app(tmp_path, sample=False)
    assert _run(tmp_path, monkeypatch, SelectionError("unknown model", model="openrouter/nope")) == 2
    assert "model selection failed (reason=unknown model (model=openrouter/nope))" in capsys.readouterr().err
    assert not list(eval_dir.glob("RESULTS*.md"))


def test_a_model_other_than_the_default_writes_its_own_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    eval_dir = _write_app(tmp_path, sample=False)
    assert _run(tmp_path, monkeypatch, ROUTER) == 0
    text = _results(eval_dir, "RESULTS.openrouter-mistral-small-2603.md")
    assert "- Model: openrouter/mistral-small-2603" in text and "- Route: openrouter" in text
    assert (eval_dir / "calls.openrouter-mistral-small-2603.jsonl").exists()
    assert not (eval_dir / "RESULTS.md").exists() and not (eval_dir / "calls.jsonl").exists()
    assert "RESULTS.openrouter-mistral-small-2603.md" in capsys.readouterr().out


def test_a_sample_run_of_another_model_keeps_the_sample_name(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    eval_dir = _write_app(tmp_path)
    assert _run(tmp_path, monkeypatch, ROUTER) == 0
    assert (eval_dir / "RESULTS.sample.openrouter-mistral-small-2603.md").exists()
    assert (eval_dir / "calls.sample.openrouter-mistral-small-2603.jsonl").exists()


def test_model_on_a_task_without_a_selection_stops_the_eval(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    eval_dir = _write_app(tmp_path, sample=False)
    monkeypatch.setenv("CASE_MODEL", "openrouter/mistral-small-2603")
    argv = [
        "--app",
        APP,
        "--root",
        str(tmp_path),
        "--task",
        "caseshared.evals.test_prompt_version:right",
        "--runs",
        "1",
    ]
    ticks = itertools.count()
    assert run_main(argv, now=NOW, timer=lambda: float(next(ticks))) == 2
    assert "model_selection" in capsys.readouterr().err
    assert not list(eval_dir.glob("RESULTS*.md"))


CHAIN = Selection(
    "openrouter/deepseek-v4-flash", "openrouter+local", False, "", False, ("local/gemma4:e4b-mlx",), (4.0,), "1"
)


def test_a_chain_is_named_by_its_name_and_has_its_own_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    eval_dir = _write_app(tmp_path, sample=False)
    assert _run(tmp_path, monkeypatch, CHAIN) == 0
    text = _results(eval_dir, "RESULTS.chain-1.md")
    assert "- Model: chain-1" in text and "- Route: openrouter+local" in text
    assert not (eval_dir / "RESULTS.md").exists()
