"""Contracts accept a valid example and refuse unknown fields and out-of-list values."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from radar.contracts import Alert, Signature, Ticket

pytestmark = pytest.mark.req("T-SCAFFOLD")
FIXTURES = Path(__file__).resolve().parents[2] / "tests" / "fixtures"

ALERT: dict[str, Any] = {
    "alert_id": "a-001",
    "source": "ai",
    "title": "Lab results: view: missing",
    "signature": "lab_result/view/missing_or_empty",
    "count": 5,
    "baseline_per_hour": 0.5,
    "first_seen": "2026-11-30T07:40:00",
    "customers": 3,
    "release": "24.2",
    "team": "Lab",
    "examples": ["T-101", "T-107", "T-112"],
    "safety_flag": True,
    "degraded": False,
    "versions": {"prompt": "signature@v1", "enums": "v1", "model": "fake"},
}


def test_valid_alert_and_signature_pass() -> None:
    alert = Alert.model_validate(ALERT)
    sig = Signature(object="lab_result", action="view", symptom="missing_or_empty")
    assert alert.count == 5 and alert.examples == ("T-101", "T-107", "T-112")
    assert sig.key == alert.signature


def test_unknown_field_is_refused() -> None:
    with pytest.raises(ValidationError, match="extra_forbidden"):
        Alert.model_validate({**ALERT, "priority": "low"})


def test_out_of_list_value_is_refused() -> None:
    with pytest.raises(ValidationError, match="literal_error"):
        Signature.model_validate({"object": "lab_result", "action": "view", "symptom": "urgent"})


def test_more_than_three_examples_is_refused() -> None:
    with pytest.raises(ValidationError, match="too_long"):
        Alert.model_validate({**ALERT, "examples": ["T-1", "T-2", "T-3", "T-4"]})


def test_mini_stream_fixture_matches_the_ticket_contract() -> None:
    lines = (FIXTURES / "mini-stream.jsonl").read_text(encoding="utf-8").splitlines()
    tickets = [Ticket.model_validate_json(line) for line in lines]
    assert len(tickets) == 8
    assert len({t.id for t in tickets}) == 8


@pytest.mark.parametrize("alert_id", ["a-1", "A-001", "a-0001", "b-001", ""])
def test_alert_id_must_be_a_dash_three_digits(alert_id: str) -> None:
    with pytest.raises(ValidationError, match="string_pattern_mismatch"):
        Alert.model_validate({**ALERT, "alert_id": alert_id})


def test_alert_source_is_ai_or_rules_only() -> None:
    assert Alert.model_validate({**ALERT, "source": "rules"}).source == "rules"
    with pytest.raises(ValidationError, match="literal_error"):
        Alert.model_validate({**ALERT, "source": "model"})


def test_alert_id_and_source_are_required() -> None:
    with pytest.raises(ValidationError, match="missing"):
        Alert.model_validate({k: v for k, v in ALERT.items() if k not in {"alert_id", "source"}})
