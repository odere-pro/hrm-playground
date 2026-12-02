"""Builds the pipeline from its parts. The owner replaces `replay` step by step (T-M1 to T-M11).

Dependencies come in through `Deps`, so outcome tests call the same entry point as production with a fake
gateway, a fixed clock and a synthetic stream reader.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol

from caseshared.gateway.client import Gateway
from caseshared.gateway.config import load_config
from radar.contracts import Ticket

NOT_BUILT = "not_built"
APP_ROOT = Path(__file__).resolve().parents[2]
MODELS_PATH = APP_ROOT.parent / "models.yaml"
AUDIT_PATH = APP_ROOT / "out" / "audit.jsonl"


class Clock(Protocol):
    """Anything that tells the time."""

    def now(self) -> datetime: ...


class SystemClock:
    """The wall clock, in UTC."""

    def now(self) -> datetime:
        return datetime.now(UTC)


def read_stream(path: Path) -> tuple[Ticket, ...]:
    """Read a JSON Lines ticket stream; blank lines are skipped."""
    lines = path.read_text(encoding="utf-8").splitlines()
    return tuple(Ticket.model_validate_json(line) for line in lines if line.strip())


@dataclass(frozen=True)
class Deps:
    """What the pipeline needs from outside: the model door, the time, a stream reader and the audit file."""

    gateway: Gateway
    clock: Clock
    read_stream: Callable[[Path], tuple[Ticket, ...]]
    audit_path: Path = AUDIT_PATH


def default_deps() -> Deps:
    """Production dependencies: the gateway on the repo `models.yaml`, the wall clock and the file reader."""
    return Deps(gateway=Gateway(load_config(MODELS_PATH)), clock=SystemClock(), read_stream=read_stream)


def replay(stream: Path, deps: Deps | None = None) -> dict[str, str]:
    """Replay a ticket stream and return a content-free result. Not built yet."""
    return {"error_code": NOT_BUILT}
