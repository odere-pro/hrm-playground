"""Outcome test through the CLI entry: the scaffold answers `not_built` with exit code 3."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from refcheck.cli import EXIT_ERROR, main
from refcheck.testkit import fake_deps, fixture_path

pytestmark = pytest.mark.req("R-SCAFFOLD")


def test_check_prints_not_built_and_exits_3(capsys: pytest.CaptureFixture[str]) -> None:
    """Scaffold only: replace at R-M1."""
    code = main(["check", str(fixture_path("sr-001"))])
    out = json.loads(capsys.readouterr().out)
    assert code == EXIT_ERROR == 3
    assert out == {"error_code": "not_built"}


def test_check_without_bundle_is_a_usage_error() -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["check"])
    assert exit_info.value.code == 2


def test_check_takes_fake_deps_through_the_cli_seam(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Scaffold only: replace at R-M1. The seam passes ``deps`` to the check; the scaffold still says not_built."""
    code = main(["check", str(fixture_path("sr-001"))], fake_deps(tmp_path))
    assert code == EXIT_ERROR
    assert json.loads(capsys.readouterr().out) == {"error_code": "not_built"}
