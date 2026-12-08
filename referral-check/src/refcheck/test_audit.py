"""R-M10: one audit line per check with no free text; traces hold no content."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from opentelemetry.sdk.trace import ReadableSpan
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from caseshared.audit.audit import ENV_KEY, ref_hash
from caseshared.gateway.tracing import JsonlSpanExporter, tracing
from refcheck.contracts import CheckError, CheckResult
from refcheck.fhir.bundle import load_referral
from refcheck.testkit import (
    answer,
    fake_deps,
    fake_model,
    fixture_path,
    gateway,
    load_bundle,
    planted_pii,
    replace_deps,
)
from refcheck.wiring import check_bundle

pytestmark = pytest.mark.req("R-M10")
MIN_WORD = 5


def _input_words(bundle: str, allowed: str) -> set[str]:
    text = load_referral(load_bundle(bundle)).text
    words = {w.lower() for w in re.findall(r"[A-Za-z]+", text) if len(w) >= MIN_WORD}
    return {w for w in words if w not in allowed.lower()}


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def test_one_audit_line_per_check_without_input_words(tmp_path: Path) -> None:
    deps = fake_deps(tmp_path)
    result = check_bundle(fixture_path("sr-002"), deps)
    assert isinstance(result, CheckResult)
    lines = _lines(deps.audit_path)
    assert len(lines) == 1
    line = json.loads(lines[0])
    assert line["app"] == "refcheck" and line["rules"] == "cardiology-v1"
    assert line["user"] == "cli" and line["latency_ms"] >= 0
    for field in ("subject_ref", "model", "prompt", "latency_ms"):
        assert field in line
    leaked = [w for w in _input_words("sr-002", lines[0]) if w in lines[0].lower()]
    assert leaked == []
    assert not [p for p in planted_pii("sr-002") if p in lines[0]]


def test_patient_ref_is_an_hmac_of_the_environment_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(ENV_KEY, "key-one")
    deps = fake_deps(tmp_path)
    check_bundle(fixture_path("sr-001"), deps)
    patient = load_referral(load_bundle("sr-001")).patient_ref
    assert json.loads(_lines(deps.audit_path)[0])["subject_ref"] == ref_hash(patient, b"key-one")


def test_missing_key_gives_error_code_and_one_audit_line(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(ENV_KEY, raising=False)
    deps = fake_deps(tmp_path)
    assert check_bundle(fixture_path("sr-001"), deps) == CheckError(error_code="audit_key_missing")
    line = json.loads(_lines(deps.audit_path)[0])
    assert line["result"] == "audit_key_missing" and line["subject_ref"] == ""


def test_bad_bundle_also_writes_one_audit_line(tmp_path: Path) -> None:
    deps = fake_deps(tmp_path)
    check_bundle(tmp_path / "missing.json", deps)
    line = json.loads(_lines(deps.audit_path)[0])
    assert line["result"] == "bad_bundle"


def test_a_crash_inside_the_check_still_leaves_one_audit_line(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def crash(*_args: object) -> None:
        raise RuntimeError("check crashed")

    monkeypatch.setattr("refcheck.wiring._check", crash)
    deps = fake_deps(tmp_path)
    with pytest.raises(RuntimeError):
        check_bundle(fixture_path("sr-001"), deps)
    lines = _lines(deps.audit_path)
    assert len(lines) == 1
    assert json.loads(lines[0])["result"] == "check_failed"


def test_audit_line_time_comes_from_the_clock(tmp_path: Path) -> None:
    deps = fake_deps(tmp_path)
    check_bundle(fixture_path("sr-001"), deps)
    assert json.loads(_lines(deps.audit_path)[0])["ts"].startswith("2026-12-02T09:00:00")


def test_tracing_settings_exclude_content(tmp_path: Path) -> None:
    with tracing(JsonlSpanExporter(tmp_path / "spans.jsonl")) as settings:
        assert settings.include_content is False


def _span_text(span: ReadableSpan) -> str:
    values = [str(v) for v in (span.attributes or {}).values()]
    values += [str(v) for event in span.events for v in (event.attributes or {}).values()]
    return " ".join(values)


def test_traces_hold_no_input_words(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("OTEL_EXPORTER_OTLP_ENDPOINT", "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT", "LANGSMITH_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    exporter = InMemorySpanExporter()
    model = fake_model(answer({"clinical_question": ("present", "[NAME-1]")}))
    with tracing(exporter) as settings:
        deps = replace_deps(fake_deps(tmp_path, model), gateway=gateway(model, instrument=settings))
        result = check_bundle(fixture_path("sr-002"), deps)
    assert isinstance(result, CheckResult)
    spans = exporter.get_finished_spans()
    assert len(spans) > 0
    seen = " ".join(_span_text(span) for span in spans).lower()
    leaked = [w for w in _input_words("sr-002", "") if w in seen]
    assert len(leaked) == 0, f"{len(leaked)} input words in spans"
