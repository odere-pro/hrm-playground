"""Outcome tests through the CLI entry: a usage error, and the fake deps that reach the check."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from refcheck.cli import EXIT_OK, main
from refcheck.contracts import CheckResult
from refcheck.testkit import fake_deps, fixture_path

pytestmark = pytest.mark.req("R-M8")


def test_check_without_bundle_is_a_usage_error() -> None:
    with pytest.raises(SystemExit) as exit_info:
        main(["check"])
    assert exit_info.value.code == 2


def test_check_takes_fake_deps_through_the_cli_seam(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    deps = fake_deps(tmp_path)
    code = main(["check", str(fixture_path("sr-001"))], deps)
    result = CheckResult.model_validate(json.loads(capsys.readouterr().out))
    assert code == EXIT_OK
    assert result.referral_id
    assert deps.audit_path.read_text(encoding="utf-8").count("\n") == 1
