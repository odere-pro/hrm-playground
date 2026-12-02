import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from caseshared.audit.audit import AuditEvent, AuditWriter, ref_hash

pytestmark = pytest.mark.req("SH-AUDIT")
KEY = b"test-key-not-secret"


def _event(**over: object) -> AuditEvent:
    base: dict[str, object] = {
        "app": "referral-check",
        "event": "check",
        "result": "ok",
        "request_id": "r-1",
        "user": "u-42",
        "subject_ref": ref_hash("Patient/p1", KEY),
        "model": "local/gemma4:e4b-mlx",
        "prompt": "extract@v1",
        "rules": "cardiology-v1",
        "latency_ms": 1520,
        "counts": {"findings": 2},
    }
    base.update(over)
    return AuditEvent.model_validate(base)


def test_line_is_written_as_json(tmp_path: Path) -> None:
    w = AuditWriter(tmp_path / "audit.jsonl")
    w.write(_event())
    line = json.loads((tmp_path / "audit.jsonl").read_text().splitlines()[0])
    assert line["event"] == "check" and line["counts"] == {"findings": 2}


def test_free_text_is_refused() -> None:
    with pytest.raises(ValidationError):
        _event(result="patient has chest pain")


def test_unknown_field_is_refused() -> None:
    with pytest.raises(ValidationError):
        _event(note="anything")


def test_ref_hash_is_keyed_and_stable() -> None:
    assert ref_hash("Patient/p1", KEY) == ref_hash("Patient/p1", KEY)
    assert ref_hash("Patient/p1", KEY) != ref_hash("Patient/p1", b"other")
    assert "p1" not in ref_hash("Patient/p1", KEY)
