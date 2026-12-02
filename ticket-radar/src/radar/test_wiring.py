"""The wiring seam: fake dependencies go in through the one entry point, and the default ones build offline."""

from __future__ import annotations

from pathlib import Path

import pytest

from radar.contracts import Ticket
from radar.testkit import FIXTURES, START, FixedClock, build_stream, failing_model, gateway
from radar.wiring import AUDIT_PATH, NOT_BUILT, Deps, default_deps, read_stream, replay

pytestmark = pytest.mark.req("T-SCAFFOLD")
STREAM = FIXTURES / "mini-stream.jsonl"


def _fake_deps() -> Deps:
    def reader(path: Path) -> tuple[Ticket, ...]:
        return build_stream([0, 5], text="The lab list is empty")

    return Deps(gateway=gateway(failing_model()), clock=FixedClock(), read_stream=reader)


def test_entry_point_takes_fake_deps_and_says_not_built() -> None:
    """Scaffold only: replace at T-M1."""
    deps = _fake_deps()
    assert replay(STREAM, deps) == {"error_code": NOT_BUILT}
    assert deps.clock.now() == START


def test_entry_point_without_deps_says_not_built() -> None:
    """Scaffold only: replace at T-M1."""
    assert replay(STREAM) == {"error_code": NOT_BUILT}


def test_default_deps_build_without_network() -> None:
    deps = default_deps()
    assert deps.gateway.override is None
    assert deps.clock.now().tzinfo is not None
    assert len(deps.read_stream(STREAM)) > 0
    assert deps.audit_path == AUDIT_PATH and deps.audit_path.parent.name == "out"


def test_read_stream_parses_the_fixture_into_tickets() -> None:
    tickets = read_stream(STREAM)
    assert tickets[0].id == "T-101"
    assert all(isinstance(t, Ticket) for t in tickets)


def test_read_stream_skips_blank_lines(tmp_path: Path) -> None:
    path = tmp_path / "s.jsonl"
    line = build_stream([0], text="x")[0].model_dump_json()
    path.write_text(f"{line}\n\n{line}\n", encoding="utf-8")
    assert len(read_stream(path)) == 2
