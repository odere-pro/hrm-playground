"""R-M8, S18: `stated_absent` makes a referral complete only for an element with `absent_ok: true`."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from refcheck.cli import EXIT_OK, main
from refcheck.contracts import CheckResult, Finding
from refcheck.rules.assemble import assemble
from refcheck.testkit import fake_deps, fixture_path

pytestmark = pytest.mark.req("R-M8")


def _run_with(
    capsys: pytest.CaptureFixture[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch, absent: str
) -> dict[str, Any]:
    def fixed_assemble(referral: Any, checklist: Any, findings: Any, **kwargs: Any) -> CheckResult:
        chosen = [
            Finding(element=name, status="stated_absent" if name == absent else "present", source="rule")
            for name in checklist.names()
        ]
        return assemble(referral, checklist, chosen, **kwargs)

    monkeypatch.setattr("refcheck.wiring.assemble", fixed_assemble)
    code = main(["check", str(fixture_path("sr-001"))], deps=fake_deps(tmp_path))
    assert code == EXIT_OK
    out: dict[str, Any] = json.loads(capsys.readouterr().out)
    return out


def test_stated_absent_where_absence_is_not_allowed_is_not_complete(
    capsys: pytest.CaptureFixture[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = _run_with(capsys, tmp_path, monkeypatch, absent="clinical_question")
    assert out["complete"] is False


def test_stated_absent_where_absence_is_allowed_is_complete(
    capsys: pytest.CaptureFixture[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    out = _run_with(capsys, tmp_path, monkeypatch, absent="ecg")
    assert out["complete"] is True
