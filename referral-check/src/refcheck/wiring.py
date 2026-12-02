"""The only composition root. Builds the check from fhir, rules, extract, validate and merge.

Not built yet: every call returns `CheckError(error_code="not_built")`. Dependencies come in through `Deps`, so
outcome tests call the same entry point as production with a fake gateway, a fixed clock and a fixture reader.
"""

from __future__ import annotations

import json
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol

from caseshared.gateway.client import Gateway
from caseshared.gateway.config import load_config
from refcheck.contracts import CheckError, CheckResult

NOT_BUILT = "not_built"
APP_ROOT = Path(__file__).resolve().parents[2]
MODELS_PATH = APP_ROOT.parent / "models.yaml"
AUDIT_PATH = APP_ROOT / "out" / "audit.jsonl"
DEFAULT_USER = "cli"


class Clock(Protocol):
    """Anything that tells the time."""

    def now(self) -> datetime: ...


class SystemClock:
    """The wall clock, in UTC."""

    def now(self) -> datetime:
        return datetime.now(UTC)


def read_bundle(path: Path) -> dict[str, Any]:
    """Read one FHIR bundle file as a plain dict."""
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data


def new_request_id() -> str:
    """A fresh random request id for one check."""
    return uuid.uuid4().hex


@dataclass(frozen=True)
class Deps:
    """What the check needs from outside: the model door, the time, a bundle reader, the audit file and ids."""

    gateway: Gateway
    clock: Clock
    read_bundle: Callable[[Path], dict[str, Any]]
    audit_path: Path = AUDIT_PATH
    user: str = DEFAULT_USER
    new_request_id: Callable[[], str] = field(default=new_request_id)


def default_deps() -> Deps:
    """Production dependencies: the gateway on the repo `models.yaml`, the wall clock and the file reader."""
    return Deps(gateway=Gateway(load_config(MODELS_PATH)), clock=SystemClock(), read_bundle=read_bundle)


def check_bundle(bundle_path: Path, deps: Deps | None = None) -> CheckResult | CheckError:
    """Check one FHIR bundle file and return the findings or an error code."""
    return CheckError(error_code=NOT_BUILT)
