"""One content-free audit line per check (R-M10): ids, codes, counts, hashes, versions and timings only."""

from __future__ import annotations

import hashlib
import os
from collections import Counter
from dataclasses import dataclass
from datetime import datetime

from caseshared.audit.audit import ENV_KEY, AuditEvent, ref_hash
from refcheck.contracts import CheckError, CheckResult
from refcheck.extract.call import PII_REFUSED, PROMPT_VERSION, Extraction

APP = "refcheck"
EVENT = "check"
HASH_CHARS = 16
MISSING_KEY = "audit_key_missing"
CHECK_FAILED = "check_failed"


@dataclass(frozen=True)
class Outcome:
    """A check result with what the audit line needs: the patient ref and the rules version."""

    result: CheckResult | CheckError
    patient_ref: str = ""
    rules: str = ""
    extraction: Extraction | None = None


@dataclass(frozen=True)
class Call:
    """Who asked, when, and how long the check took."""

    user: str
    request_id: str
    at: datetime
    latency_ms: int


def env_audit_key() -> bytes | None:
    """The HMAC key from the environment, or None when it is not set."""
    raw = os.environ.get(ENV_KEY)
    return raw.encode() if raw else None


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:HASH_CHARS]


def _result_code(result: CheckResult | CheckError, extraction: Extraction | None) -> str:
    if isinstance(result, CheckError):
        return result.error_code
    if extraction is not None and extraction.error_code == PII_REFUSED:
        return PII_REFUSED
    return "degraded" if result.degraded else "ok"


def _counts(outcome: Outcome) -> dict[str, int]:
    counts: dict[str, int] = {}
    if isinstance(outcome.result, CheckResult):
        counts["findings"] = len(outcome.result.findings)
        counts.update(Counter(f"status_{f.status}" for f in outcome.result.findings))
    if outcome.extraction is not None:
        counts["input_tokens"] = outcome.extraction.input_tokens
        counts["output_tokens"] = outcome.extraction.output_tokens
    return counts


def patient_ref_hash(patient_ref: str, key: bytes | None) -> str:
    """Keyed hash of the patient ref; empty when there is no ref or no key."""
    if not patient_ref or key is None:
        return ""
    return ref_hash(patient_ref, key)


def audit_event(outcome: Outcome, call: Call, key: bytes | None) -> AuditEvent:
    """Build the audit line. Free text never enters it: the result is hashed, the patient ref is keyed-hashed."""
    ex = outcome.extraction
    model = (ex.model or "") if ex is not None else ""
    hashes = {"out_hash": _digest(outcome.result.model_dump_json())}
    if ex is not None:
        hashes["in_hash"] = _digest(ex.sent_text)
    return AuditEvent(
        ts=call.at.isoformat(timespec="milliseconds"),
        app=APP,
        event=EVENT,
        result=_result_code(outcome.result, ex),
        request_id=call.request_id,
        user=call.user,
        subject_ref=patient_ref_hash(outcome.patient_ref, key),
        route=model.split("/")[0],
        model=model,
        prompt=PROMPT_VERSION if model else "",
        rules=outcome.rules,
        degraded=isinstance(outcome.result, CheckResult) and outcome.result.degraded,
        latency_ms=call.latency_ms,
        counts=_counts(outcome),
        hashes=hashes,
    )


__all__ = ["CHECK_FAILED", "MISSING_KEY", "Call", "Outcome", "audit_event", "env_audit_key"]
