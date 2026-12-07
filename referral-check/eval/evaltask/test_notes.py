from __future__ import annotations

import asyncio
import re
import shutil
from datetime import UTC, datetime
from pathlib import Path

import pytest

from caseshared.evals.runner import EvalPlan, EvalReport, RunInfo, run_eval
from evaltask.notes import app_notes
from evaltask.scorer import score
from evaltask.task import APP_ROOT, build_task
from refcheck.testkit import answer, fake_deps, fake_model

pytestmark = pytest.mark.req("R-M12")

EVAL_SOURCE = APP_ROOT / "eval"
MAX_WORDS = 25
RUNS = 2
INFO = RunInfo(
    "referral-check", datetime(2026, 12, 7, tzinfo=UTC), "local/fake", "local", "extract@v1", "make eval", RUNS
)


def _eval_dir(tmp_path: Path) -> Path:
    target = tmp_path / "eval"
    target.mkdir()
    for name in ("cases.yaml", "thresholds.yaml", "test.sha256"):
        shutil.copy(EVAL_SOURCE / name, target / name)
    return target


def _run(tmp_path: Path) -> tuple[EvalReport, str]:
    eval_dir = _eval_dir(tmp_path)
    task = build_task(lambda: fake_deps(tmp_path, fake_model(answer({}))))
    plan = EvalPlan(eval_dir, INFO, task, score, notes=app_notes, warm_up=True)
    report = asyncio.run(run_eval(plan))
    return report, (eval_dir / report.results_file).read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def run_once(tmp_path_factory: pytest.TempPathFactory) -> tuple[EvalReport, str]:
    return _run(tmp_path_factory.mktemp("notes"))


def _lines(text: str) -> list[str]:
    body = text.split("## Run notes\n\n")[1].split("\n\n## ")[0]
    return [line.removeprefix("- ") for line in body.splitlines()]


def test_run_notes_hold_each_app_note_and_each_generic_note(run_once: tuple[EvalReport, str]) -> None:
    report, text = run_once
    lines = _lines(text)
    joined = "\n".join(lines)
    cases = len(report.model.case_ids)
    assert f"Run size: {cases} cases x {RUNS} runs = {cases * RUNS} model calls." in lines
    assert "Warm-up call: one model call ran before the run and took" in joined
    assert "Shasum S0 (before the run) and S1 (after the run) are equal." in joined
    assert any(line.startswith("Failed thresholds:") for line in lines)
    assert any(line.startswith("S13:") for line in lines)
    assert any(line.startswith("S14:") for line in lines)
    assert any(line.startswith("R-M12: injection case") for line in lines)
    assert any(line.startswith("Model misses:") for line in lines)


def test_each_note_sentence_has_25_words_or_fewer(run_once: tuple[EvalReport, str]) -> None:
    _, text = run_once
    sentences = [s for line in _lines(text) for s in re.split(r"(?<=[.!?])\s+", line) if s]
    assert sentences and all(len(s.split()) <= MAX_WORDS for s in sentences)


def test_miss_lines_name_case_ids_and_counts_only(run_once: tuple[EvalReport, str]) -> None:
    report, _ = run_once
    notes = app_notes(report, [])
    misses = [n for n in notes if n.startswith("Miss: ")]
    assert misses and all(re.fullmatch(r"Miss: [\w-]+ \(\w+ split\), \d+ of \d+ runs\.", m) for m in misses)


def test_run_notes_name_the_analysed_case_and_link_the_evidence(run_once: tuple[EvalReport, str]) -> None:
    _, text = run_once
    assert "- Analysed failure: case-06, see referral-check/spec/8-evidence.md." in text
