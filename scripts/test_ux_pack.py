"""Tests for the UX data pack (R-S1, R-M8): schema, coverage, index, no gateway call, same bytes."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, get_args

import pytest
from jsonschema import Draft202012Validator

from caseshared.gateway.client import Gateway
from refcheck.contracts import Source, Status
from refcheck.schema import ERROR_CODES, build_schema
from scripts import ux_pack

pytestmark = [pytest.mark.req("R-S1"), pytest.mark.req("R-M8")]

EXPECTED_STATES = {
    "ok-complete",
    "ok-mixed",
    "status-missing",
    "status-unclear",
    "status-conflict",
    "status-outdated",
    "status-present",
    "status-stated-absent",
    "degraded-model-down",
    "degraded-model-slow",
    "degraded-pii-refused",
    "error-bad-bundle",
    "error-bad-checklist",
    "error-audit-key-missing",
}


@pytest.fixture
def pack(tmp_path: Path) -> Path:
    out_dir = tmp_path / "data" / "synthetic" / "ux"
    assert ux_pack.main(["--out-dir", str(out_dir)]) == ux_pack.EXIT_OK
    return out_dir


def _payloads(pack: Path) -> dict[str, dict[str, Any]]:
    return {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in sorted(pack.glob("*.json"))}


def test_each_file_validates_against_the_published_schema(pack: Path) -> None:
    validator = Draft202012Validator(build_schema())
    outcomes = {name: validator.is_valid(payload) for name, payload in _payloads(pack).items()}
    assert outcomes == dict.fromkeys(EXPECTED_STATES, True)


def test_the_pack_lists_each_named_state(pack: Path) -> None:
    assert {state.name for state in ux_pack.STATES} == EXPECTED_STATES
    assert set(_payloads(pack)) == EXPECTED_STATES


def test_the_pack_holds_each_status_source_and_error_code(pack: Path) -> None:
    payloads = _payloads(pack).values()
    findings = [f for p in payloads for f in p.get("findings", [])]
    assert {f["status"] for f in findings} == set(get_args(Status))
    assert {f["source"] for f in findings} == set(get_args(Source))
    assert {p["error_code"] for p in payloads if "error_code" in p} == set(ERROR_CODES)


def test_the_pack_holds_degraded_and_error_states(pack: Path) -> None:
    payloads = _payloads(pack)
    degraded = {name for name, p in payloads.items() if p.get("degraded") is True}
    errors = {name for name, p in payloads.items() if "error_code" in p}
    assert degraded == {name for name in EXPECTED_STATES if name.startswith("degraded-")}
    assert errors == {name for name in EXPECTED_STATES if name.startswith("error-")}


def test_index_has_one_row_for_each_file(pack: Path) -> None:
    rows = [line for line in (pack / "index.md").read_text(encoding="utf-8").splitlines() if line.startswith("| `")]
    files = sorted(path.name for path in pack.glob("*.json"))
    assert sorted(row.split("`")[1] for row in rows) == files
    assert len(rows) == len(EXPECTED_STATES)


def test_no_gateway_call_and_no_gateway_import(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*args: object, **kwargs: object) -> None:
        raise AssertionError("gateway used")

    monkeypatch.setattr(Gateway, "run", refuse)
    monkeypatch.setattr(Gateway, "__init__", refuse)
    before = {name for name in sys.modules if name.startswith("caseshared.gateway")}
    ux_pack.write_pack(tmp_path / "data" / "synthetic" / "ux")
    source = Path(ux_pack.__file__).read_text(encoding="utf-8")
    assert "caseshared.gateway" not in source
    assert {name for name in sys.modules if name.startswith("caseshared.gateway")} == before


def _bytes(folder: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in sorted(folder.iterdir())}


def test_same_seed_gives_same_bytes_and_other_seed_differs(tmp_path: Path) -> None:
    first, second, other = (tmp_path / name / "data" / "synthetic" / "ux" for name in ("a", "b", "c"))
    ux_pack.write_pack(first, seed=3)
    ux_pack.write_pack(second, seed=3)
    ux_pack.write_pack(other, seed=4)
    assert _bytes(first) == _bytes(second)
    assert _bytes(first) != _bytes(other)


def test_output_outside_synthetic_data_is_refused(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    target = tmp_path / "elsewhere"
    assert ux_pack.main(["--out-dir", str(target)]) == ux_pack.EXIT_BAD_FOLDER
    assert not target.exists()
    assert "refused" in capsys.readouterr().out


def test_stale_pack_file_is_removed(tmp_path: Path) -> None:
    out_dir = tmp_path / "data" / "synthetic" / "ux"
    out_dir.mkdir(parents=True)
    (out_dir / "old-state.json").write_text("{}", encoding="utf-8")
    ux_pack.write_pack(out_dir)
    assert not (out_dir / "old-state.json").exists()
