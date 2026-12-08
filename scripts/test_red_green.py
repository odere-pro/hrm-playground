"""Tests for the red-then-green record."""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from scripts import red_green
from scripts.red_green import FAILED, PASSED, Recorder, load, reading

pytestmark = pytest.mark.req("H-C2")

TEST_ID = "pkg/test_a.py::test_one"
REQ_ID = "R-M1"
ALLOWED_KEYS = {"test", "req", "before", "before_at", "after", "after_at"}


class StepClock:
    def __init__(self) -> None:
        self.now = datetime(2026, 1, 1, tzinfo=UTC)

    def __call__(self) -> datetime:
        self.now += timedelta(minutes=1)
        return self.now


def run_once(path: Path, clock: StepClock, result: str, test: str = TEST_ID) -> None:
    recorder = Recorder(path, clock)
    recorder.observe(test, REQ_ID, result)
    recorder.write()


def test_red_run_then_green_run_reads_as_red_then_green(tmp_path: Path) -> None:
    path, clock = tmp_path / "rg.jsonl", StepClock()
    run_once(path, clock, FAILED)
    run_once(path, clock, PASSED)
    record = load(path)[TEST_ID]
    assert (record.before, record.after) == (FAILED, PASSED)
    assert record.before_at != record.after_at
    assert reading(record) == "red then green"


def test_new_test_with_no_red_record_reads_as_no_red_run(tmp_path: Path) -> None:
    path, clock = tmp_path / "rg.jsonl", StepClock()
    run_once(path, clock, PASSED)
    record = load(path)[TEST_ID]
    assert record.before is None
    assert reading(record) == "no red run"
    assert reading(None) == "no red run"


def test_green_runs_after_the_pair_keep_the_red_record(tmp_path: Path) -> None:
    path, clock = tmp_path / "rg.jsonl", StepClock()
    for result in (FAILED, PASSED, PASSED):
        run_once(path, clock, result)
    assert reading(load(path)[TEST_ID]) == "red then green"


def test_file_holds_only_ids_requirement_ids_results_and_stamps(tmp_path: Path) -> None:
    path, clock = tmp_path / "rg.jsonl", StepClock()
    run_once(path, clock, FAILED)
    run_once(path, clock, PASSED)
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert len(rows) == 1
    assert set(rows[0]) == ALLOWED_KEYS
    assert rows[0]["req"] == REQ_ID
    assert rows[0]["before"] in {FAILED, PASSED, None}
    assert rows[0]["after"] in {FAILED, PASSED}
    for key in ("before_at", "after_at"):
        assert datetime.fromisoformat(rows[0][key]).tzinfo is not None


def test_a_failure_in_any_phase_counts_as_red(tmp_path: Path) -> None:
    recorder = Recorder(tmp_path / "rg.jsonl", StepClock())
    recorder.observe(TEST_ID, REQ_ID, FAILED)
    recorder.observe(TEST_ID, REQ_ID, PASSED)
    assert recorder.results[TEST_ID][1] == FAILED


def test_plugin_writes_nothing_without_it_and_a_file_with_it(tmp_path: Path) -> None:
    (tmp_path / "test_sample.py").write_text("def test_ok():\n    assert True\n")
    base = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--rootdir", str(tmp_path)]
    repo = Path(red_green.__file__).resolve().parent.parent
    env = {"PYTHONPATH": str(repo), "PATH": "/usr/bin:/bin"}
    plain = subprocess.run([*base, str(tmp_path)], cwd=tmp_path, env=env, capture_output=True, check=False)
    assert plain.returncode == 0
    assert not (tmp_path / "out" / "red-green.jsonl").exists()
    recorded = subprocess.run(
        [*base, "-p", "scripts.red_green", str(tmp_path)], cwd=tmp_path, env=env, capture_output=True, check=False
    )
    assert recorded.returncode == 0
    assert len(load(tmp_path / "out" / "red-green.jsonl")) == 1
