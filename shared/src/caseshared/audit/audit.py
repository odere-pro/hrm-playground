"""Content-free audit lines (one JSON object per line).

A line holds ids, codes, counts, hashes, versions and timings only. Free text cannot pass the
field pattern, and unknown fields are refused. Follows budget-buddy ADR 0024 ("the log holds
events, never data") and PDL / HSLF-FS 2016:40 (access is logged and can be followed up).
"""

from __future__ import annotations

import hashlib
import hmac
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Code = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_.:/@+-]{0,96}$")]
ENV_KEY = "AUDIT_HMAC_KEY"
SYNTHETIC_ONLY_DEV_KEY = b"dev-only-audit-key"


def ref_hash(reference: str, key: bytes) -> str:
    """Keyed hash of a record reference, so a log line links to a patient without naming one."""
    return "h:" + hmac.new(key, reference.encode(), hashlib.sha256).hexdigest()[:24]


def audit_key() -> bytes:
    raw = os.environ.get(ENV_KEY)
    return raw.encode() if raw else SYNTHETIC_ONLY_DEV_KEY


class AuditEvent(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    ts: str = Field(default_factory=lambda: datetime.now(UTC).isoformat(timespec="milliseconds"))
    app: Code
    event: Code
    result: Code
    request_id: Code
    user: Code = ""
    subject_ref: Code = ""
    route: Code = ""
    model: Code = ""
    prompt: Code = ""
    rules: Code = ""
    degraded: bool = False
    latency_ms: int = 0
    counts: dict[Code, int] = Field(default_factory=dict)
    hashes: dict[Code, Code] = Field(default_factory=dict)


class AuditWriter:
    def __init__(self, path: Path) -> None:
        self.path = path

    def write(self, event: AuditEvent) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(event.model_dump_json() + "\n")
