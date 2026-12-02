"""The test kit fakes work through the shared `Gateway` with `model_override`."""

from __future__ import annotations

import asyncio
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest
from pydantic import BaseModel

from refcheck import testkit
from refcheck.testkit import (
    FIXED_NOW,
    FixedClock,
    answer,
    bundle_with,
    failing_model,
    fake_deps,
    fake_model,
    fixture_path,
    gateway,
    hanging_model,
    load_bundle,
    planted_pii,
    raw_model,
    replace_deps,
)

pytestmark = pytest.mark.req("R-SCAFFOLD")
TEXT = "Referral to cardiology. Chest pain on exertion for 3 months. Please assess."


class Probe(BaseModel):
    element: str
    status: str
    quote: str | None


class Answer(BaseModel):
    elements: list[Probe]


def test_fake_model_output_comes_back_through_gateway() -> None:
    want = Probe(element="clinical_question", status="unclear", quote="Please assess.")
    res = asyncio.run(gateway(fake_model(want)).run("extract", instructions="x", user_text=TEXT, output_type=Probe))
    assert res.output == want
    assert not res.degraded and res.model == "override"


def test_failing_model_gives_degraded_result() -> None:
    res = asyncio.run(gateway(failing_model()).run("extract", instructions="x", user_text=TEXT, output_type=Probe))
    assert res.degraded and res.output is None and res.error_code == "ConnectionError"


def test_hanging_model_times_out_degraded() -> None:
    gw = gateway(hanging_model(), timeout_s=0.05)
    res = asyncio.run(gw.run("extract", instructions="x", user_text=TEXT, output_type=Probe))
    assert res.degraded and res.error_code == "timeout"


def test_bad_json_gives_degraded_result() -> None:
    res = asyncio.run(
        gateway(raw_model("not json")).run("extract", instructions="x", user_text=TEXT, output_type=Probe)
    )
    assert res.degraded and res.output is None


def test_fixed_clock_does_not_move() -> None:
    clock = FixedClock()
    assert clock.now() == clock.now() == datetime(2026, 12, 2, 9, 0, tzinfo=UTC)


def test_fixture_bundle_holds_the_brief_referral() -> None:
    bundle = load_bundle("sr-001")
    kinds = sorted(e["resource"]["resourceType"] for e in bundle["entry"])
    assert kinds == ["MedicationStatement", "MedicationStatement", "Observation", "Patient", "ServiceRequest"]


def test_fake_deps_are_offline_fixed_and_write_under_tmp(tmp_path: Path) -> None:
    deps = fake_deps(tmp_path)
    assert deps.gateway.override is not None and deps.clock.now() == FIXED_NOW
    assert deps.audit_path.parent == tmp_path and deps.new_request_id() == "req-test"
    assert deps.read_bundle(fixture_path("sr-001")) == load_bundle("sr-001")


def test_replace_deps_changes_one_field_and_keeps_the_rest(tmp_path: Path) -> None:
    deps = fake_deps(tmp_path)
    other = replace_deps(deps, user="gp-1")
    assert other.user == "gp-1" and deps.user == "cli" and other.audit_path == deps.audit_path
    with pytest.raises(TypeError):
        replace_deps(deps, colour="red")


def test_answer_builds_the_extract_shape_and_goes_through_the_gateway() -> None:
    want = answer({"clinical_question": ("unclear", "Please assess."), "allergies": ("missing", None)})
    assert want == {
        "elements": [
            {"element": "clinical_question", "status": "unclear", "quote": "Please assess."},
            {"element": "allergies", "status": "missing", "quote": None},
        ]
    }
    res = asyncio.run(gateway(fake_model(want)).run("extract", instructions="x", user_text=TEXT, output_type=Answer))
    assert res.output == Answer.model_validate(want)


def test_bundle_with_writes_a_mutated_copy_and_leaves_the_fixture(tmp_path: Path) -> None:
    def drop_notes(bundle: dict[str, Any]) -> None:
        bundle["entry"] = [e for e in bundle["entry"] if e["resource"]["resourceType"] != "ServiceRequest"]

    path = bundle_with("sr-001", tmp_path, drop_notes)
    assert path.parent == tmp_path
    assert len(json.loads(path.read_text(encoding="utf-8"))["entry"]) == 4
    assert len(load_bundle("sr-001")["entry"]) == 5


def test_gateway_passes_the_instrument_setting() -> None:
    assert gateway(fake_model({}), instrument=True).instrument is True
    assert gateway(fake_model({})).instrument is False


def test_planted_pii_is_in_the_referral_text_of_its_bundle() -> None:
    planted = planted_pii("sr-002")
    note = next(
        e["resource"] for e in load_bundle("sr-002")["entry"] if e["resource"]["resourceType"] == "ServiceRequest"
    )
    text = " ".join(n["text"] for n in note["note"])
    assert len(planted) == 7
    assert [v for v in planted if v not in text] == []


def test_planted_pii_refuses_a_file_that_is_not_a_list(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "x.planted.yaml").write_text("a: 1\n", encoding="utf-8")
    monkeypatch.setattr(testkit, "FIXTURES", tmp_path)
    with pytest.raises(ValueError, match="list of non-empty strings"):
        planted_pii("x")
