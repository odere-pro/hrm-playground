"""Outcome: the CLI entry runs and reports that the pipeline is not built yet."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from radar.cli import EXIT_NOT_BUILT, main
from radar.testkit import replay_deps

pytestmark = pytest.mark.req("T-SCAFFOLD")
STREAM = Path(__file__).resolve().parents[2] / "tests" / "fixtures" / "mini-stream.jsonl"


def test_replay_exits_3_with_not_built(capsys: pytest.CaptureFixture[str]) -> None:
    """Scaffold only: replace at T-M1."""
    code = main(["replay", str(STREAM)])
    out = json.loads(capsys.readouterr().out)
    assert code == EXIT_NOT_BUILT == 3
    assert out == {"error_code": "not_built"}


def test_replay_without_a_stream_is_a_usage_error() -> None:
    with pytest.raises(SystemExit) as exc:
        main(["replay"])
    assert exc.value.code == 2


def test_replay_takes_fake_deps_through_the_cli_seam(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Scaffold only: replace at T-M1. The seam passes ``deps`` to replay; the scaffold still says not_built."""
    code = main(["replay", str(STREAM)], replay_deps(tmp_path))
    assert code == EXIT_NOT_BUILT
    assert json.loads(capsys.readouterr().out) == {"error_code": "not_built"}
