"""R-M8: the published JSON schema matches the Pydantic output contract and accepts every result."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, get_args

import pytest
from jsonschema import Draft202012Validator, ValidationError

from refcheck.cli import EXIT_OK, main
from refcheck.contracts import CheckError, CheckResult, Source, Status
from refcheck.schema import ERROR_CODES, SCHEMA_PATH, build_schema, render_schema
from refcheck.testkit import REPO_ROOT, fake_deps
from refcheck.wiring import check_bundle

pytestmark = pytest.mark.req("R-M8")
SYNTHETIC = REPO_ROOT / "referral-check" / "data" / "synthetic"
BUNDLE_COUNT = 20


def _validator() -> Draft202012Validator:
    schema = build_schema()
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def test_schema_accepts_each_result_of_the_synthetic_bundles(tmp_path: Path) -> None:
    bundles = sorted(SYNTHETIC.glob("bundle-*.json"))
    validator = _validator()
    outcomes = [
        validator.is_valid(json.loads(check_bundle(path, fake_deps(tmp_path)).model_dump_json())) for path in bundles
    ]
    assert len(bundles) == BUNDLE_COUNT
    assert outcomes == [True] * BUNDLE_COUNT


def _finding(status: str, source: str) -> dict[str, Any]:
    return {"element": "e", "status": status, "source": source}


def _result(findings: list[dict[str, Any]]) -> dict[str, Any]:
    versions = {"rules": "r", "prompt": "p", "model": None}
    return {
        "referral_id": "x",
        "specialty": "s",
        "complete": True,
        "degraded": False,
        "findings": findings,
        "versions": versions,
    }


@pytest.mark.parametrize("status", get_args(Status))
def test_schema_covers_each_status_value(status: str) -> None:
    payload = _result([_finding(status, "rule")])
    CheckResult.model_validate(payload)
    assert _validator().is_valid(payload)


@pytest.mark.parametrize("source", get_args(Source))
def test_schema_covers_each_source_value(source: str) -> None:
    assert _validator().is_valid(_result([_finding("missing", source)]))


@pytest.mark.parametrize("code", ERROR_CODES)
def test_schema_covers_each_error_code(code: str) -> None:
    payload = CheckError(error_code=code).model_dump(mode="json")
    assert _validator().is_valid(payload)


def test_schema_refuses_an_unknown_status_and_an_unknown_error_code() -> None:
    validator = _validator()
    assert not validator.is_valid(_result([_finding("bogus", "rule")]))
    assert not validator.is_valid({"error_code": "bogus"})
    with pytest.raises(ValidationError):
        validator.validate(_result([{**_finding("missing", "rule"), "extra": 1}]))


def test_schema_file_is_up_to_date() -> None:
    assert SCHEMA_PATH.read_text(encoding="utf-8") == render_schema()


def test_schema_command_writes_the_file_and_is_idempotent(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    target = tmp_path / "result.schema.json"
    assert main(["schema", "--out", str(target)]) == EXIT_OK
    first = target.read_bytes()
    assert main(["schema", "--out", str(target)]) == EXIT_OK
    assert target.read_bytes() == first
    assert first.decode("utf-8") == render_schema()
    assert capsys.readouterr().out.count("\n") == 2
