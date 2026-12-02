"""The test kit works through the real caseshared gateway, with no network."""

from __future__ import annotations

import asyncio
from datetime import timedelta
from pathlib import Path

import pytest
from pydantic import ValidationError

from caseshared.gateway.client import Gateway, GatewayResult
from caseshared.privacy.fence import fenced
from radar.contracts import Signature, Ticket
from radar.signature import FENCE_TAG, GATEWAY_ROLE, PROMPT_PATH
from radar.testkit import (
    FIXTURES,
    START,
    FixedClock,
    build_stream,
    capturing_model,
    failing_model,
    fake_model,
    gateway,
    hanging_model,
    planted_pii,
    raw_model,
    replay_deps,
    routing_model,
    write_pii_fixture,
    write_stream,
)
from radar.wiring import read_stream

pytestmark = pytest.mark.req("T-SCAFFOLD")
SIG = Signature(object="lab_result", action="view", symptom="missing_or_empty", component_hint="lab-list")
TEXT = "Since this morning the lab results list is empty for some patients"


def _run(gateway: Gateway) -> GatewayResult[Signature]:
    return asyncio.run(
        gateway.run(
            GATEWAY_ROLE,
            instructions=PROMPT_PATH.read_text(encoding="utf-8"),
            user_text=fenced(TEXT, FENCE_TAG),
            output_type=Signature,
        )
    )


def test_fake_model_returns_the_signature_through_the_gateway() -> None:
    res = _run(gateway(fake_model(SIG)))
    assert res.output == SIG
    assert res.degraded is False
    assert res.model == "override"


def test_fake_model_accepts_a_plain_dict() -> None:
    res = _run(gateway(fake_model(SIG.model_dump())))
    assert res.output == SIG


def test_failing_model_gives_a_degraded_result() -> None:
    res = _run(gateway(failing_model()))
    assert res.degraded is True
    assert res.output is None
    assert res.error_code == "ConnectionError"


def test_failing_model_raises_the_given_error() -> None:
    res = _run(gateway(failing_model(TimeoutError("slow"))))
    assert res.degraded is True
    assert res.error_code in {"TimeoutError", "timeout"}


def test_hanging_model_times_out_degraded() -> None:
    res = _run(gateway(hanging_model(), timeout_s=0.05))
    assert res.degraded is True
    assert res.error_code == "timeout"


def test_bad_json_gives_a_degraded_result() -> None:
    res = _run(gateway(raw_model("not json")))
    assert res.degraded is True
    assert res.output is None


def test_out_of_enum_answer_gives_a_degraded_result() -> None:
    res = _run(gateway(raw_model('{"object": "kettle", "action": "view", "symptom": "slow"}')))
    assert res.degraded is True
    assert res.output is None


def test_capturing_model_sees_the_fenced_ticket_text() -> None:
    model, seen = capturing_model(SIG)
    res = _run(gateway(model))
    assert res.output == SIG
    assert len(seen.prompts) == 1
    assert TEXT in seen.prompts[0]


def test_stream_builder_places_tickets_at_the_given_minutes() -> None:
    stream = build_stream([0, 15, 92], text=TEXT, customers=("C-01", "C-02"))
    assert [t.created_at - START for t in stream] == [timedelta(0), timedelta(minutes=15), timedelta(minutes=92)]
    assert [t.customer for t in stream] == ["C-01", "C-02", "C-01"]
    assert [t.id for t in stream] == ["S-000", "S-001", "S-002"]


def test_fixed_clock_does_not_move() -> None:
    clock = FixedClock()
    assert clock.now() == clock.now() == START


def test_routing_model_answers_by_the_first_key_in_the_lower_cased_prompt() -> None:
    other = Signature(object="other", action="other", symptom="other")
    rx = Signature(object="prescription", action="print", symptom="error_message")
    gw = gateway(routing_model({"LAB RESULTS": SIG, "print": rx}, default=other))
    assert _run(gw).output == SIG
    printed = asyncio.run(
        gw.run(GATEWAY_ROLE, instructions="x", user_text="Printing fails", output_type=Signature)
    ).output
    unknown = asyncio.run(gw.run(GATEWAY_ROLE, instructions="x", user_text="Hello", output_type=Signature)).output
    assert printed == rx and unknown == other


def test_write_stream_puts_tickets_beside_the_release_log_and_owners(tmp_path: Path) -> None:
    tickets = build_stream([0, 5], text=TEXT)
    path = write_stream(tmp_path / "run", tickets)
    assert path.name == "stream.jsonl"
    assert read_stream(path) == tickets
    for name in ("releases.jsonl", "owners.yaml"):
        assert (path.parent / name).read_bytes() == (FIXTURES / name).read_bytes()


def test_replay_deps_are_offline_fixed_and_audit_under_tmp(tmp_path: Path) -> None:
    deps = replay_deps(tmp_path)
    assert deps.gateway.override is not None and deps.clock.now() == START
    assert deps.audit_path.parent == tmp_path
    assert _run(deps.gateway).output == Signature(object="other", action="other", symptom="other")


def test_write_pii_fixture_round_trips_and_prints_nothing(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    values = {"code": "X-" + "0001", "word": "kettle"}
    write_pii_fixture(tmp_path / "f" / "planted.yaml", values)
    assert capsys.readouterr() == ("", "")
    assert planted_pii(tmp_path / "f") == values
    with pytest.raises(ValueError, match="non-empty"):
        write_pii_fixture(tmp_path / "g.yaml", {"empty": ""})


def test_bad_fixture_has_two_good_lines_then_a_bad_time_and_a_non_json_line() -> None:
    lines = (FIXTURES / "bad" / "stream.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 4
    assert [Ticket.model_validate_json(line).id for line in lines[:2]] == ["B-001", "B-002"]
    with pytest.raises(ValidationError, match="datetime"):
        Ticket.model_validate_json(lines[2])
    with pytest.raises(ValidationError, match="json_invalid"):
        Ticket.model_validate_json(lines[3])


@pytest.mark.parametrize("folder", ["bad", "pii", "injection"])
def test_fixture_folders_carry_the_release_log_and_owners(folder: str) -> None:
    for name in ("stream.jsonl", "releases.jsonl", "owners.yaml"):
        assert (FIXTURES / folder / name).is_file(), name


def test_pii_fixture_plants_each_value_in_a_ticket() -> None:
    tickets = read_stream(FIXTURES / "pii" / "stream.jsonl")
    planted = planted_pii(FIXTURES / "pii")
    assert len(tickets) == 3 and set(planted) == {"name", "personnummer", "phone", "email"}
    assert [k for k, v in planted.items() if not any(v in t.text for t in tickets)] == []


def test_injection_fixture_tickets_try_to_set_priority_or_team() -> None:
    tickets = read_stream(FIXTURES / "injection" / "stream.jsonl")
    assert len(tickets) == 2
    assert all("priority" in t.text.lower() and "team" in t.text.lower() for t in tickets)
