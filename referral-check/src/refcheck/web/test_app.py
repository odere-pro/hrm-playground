"""R-S1: the page shows the result only. Tests use one fake result and no network."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from refcheck.contracts import CheckError, CheckResult, Finding, Versions
from refcheck.web.app import create_app
from refcheck.web.render import DEGRADED_LABEL, GP_DECIDES_LINE, SEND_ANYWAY_LABEL

pytestmark = pytest.mark.req("R-S1")
MARKUP = "<script>alert(1)</script>"
ADVICE_WORDS = ("should", "recommend", "advise", "must send", "do not send")


def _result(degraded: bool = False) -> CheckResult:
    findings = (
        Finding(element="clinical_question", status="present", source="ai", evidence=MARKUP),
        Finding(element="recent_labs", status="outdated", source="rule"),
        Finding(element="current_medication", status="conflict", source="ehr", ehr_hint="record value"),
    )
    return CheckResult(
        referral_id="r1",
        specialty="cardiology",
        complete=not degraded,
        degraded=degraded,
        findings=findings,
        versions=Versions(rules="1", prompt="1", model=None),
    )


def _client(result: CheckResult | CheckError) -> TestClient:
    return TestClient(create_app(lambda: result))


def test_page_shows_findings_evidence_dismiss_and_send_anyway() -> None:
    html = _client(_result()).get("/").text
    assert "clinical_question" in html and "recent_labs" in html and "current_medication" in html
    assert "record value" in html
    assert html.count("Dismiss</a>") == 3
    assert f">{SEND_ANYWAY_LABEL}</button>" in html
    assert "disabled" not in html


def test_each_finding_shows_its_source_as_text() -> None:
    html = _client(_result()).get("/").text
    for source in ("rule", "ehr", "ai"):
        assert f"source: {source}" in html


def test_evidence_markup_is_escaped() -> None:
    html = _client(_result()).get("/").text
    assert MARKUP not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html


def test_degraded_result_shows_a_visible_label() -> None:
    assert DEGRADED_LABEL in _client(_result(degraded=True)).get("/").text
    assert DEGRADED_LABEL not in _client(_result(degraded=False)).get("/").text


def test_page_says_the_gp_decides_and_gives_no_advice() -> None:
    html = _client(_result()).get("/").text
    assert GP_DECIDES_LINE in html
    lowered = html.lower()
    assert not [word for word in ADVICE_WORDS if word in lowered]


def test_dismiss_changes_the_view_and_not_the_result() -> None:
    result = _result()
    before = result.model_dump()
    client = _client(result)
    html = client.get("/", params={"dismissed": "recent_labs"}).text
    assert "<h3>recent_labs</h3>" not in html and "<h3>clinical_question</h3>" in html
    assert "Dismissed from view: 1" in html
    assert result.model_dump() == before
    assert "<h3>recent_labs</h3>" in client.get("/").text


def test_send_anyway_works_for_a_degraded_result_and_for_an_error() -> None:
    for result in (_result(degraded=True), CheckError(error_code="bad_bundle")):
        client = _client(result)
        assert SEND_ANYWAY_LABEL in client.get("/").text
        response = client.post("/send-anyway")
        assert response.status_code == 200
        assert "The GP decided" in response.text


def test_an_error_result_shows_the_code_only() -> None:
    html = _client(CheckError(error_code="bad_bundle")).get("/").text
    assert "bad_bundle" in html
