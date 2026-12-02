"""The output contract accepts the design example and refuses unknown fields."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from refcheck.contracts import CheckResult

pytestmark = pytest.mark.req("R-SCAFFOLD")

DESIGN_EXAMPLE: dict[str, Any] = {
    "referral_id": "sr-007",
    "specialty": "cardiology",
    "complete": False,
    "degraded": False,
    "findings": [
        {
            "element": "current_medication",
            "status": "missing",
            "source": "ai",
            "evidence": None,
            "ehr_hint": "3 active MedicationStatement",
        },
        {"element": "clinical_question", "status": "unclear", "source": "ai", "evidence": "Please assess."},
    ],
    "versions": {"rules": "cardiology-v1", "prompt": "extract@v1", "model": "local/gemma4:e4b-mlx"},
}


def test_design_example_validates() -> None:
    result = CheckResult.model_validate(DESIGN_EXAMPLE)
    assert [f.status for f in result.findings] == ["missing", "unclear"]
    assert result.versions.prompt == "extract@v1"


def test_unknown_field_is_refused() -> None:
    with pytest.raises(ValidationError, match="extra"):
        CheckResult.model_validate({**DESIGN_EXAMPLE, "advice": "x"})


def test_unknown_finding_field_is_refused() -> None:
    bad = {**DESIGN_EXAMPLE, "findings": [{**DESIGN_EXAMPLE["findings"][0], "score": 1}]}
    with pytest.raises(ValidationError, match="extra"):
        CheckResult.model_validate(bad)


def test_unknown_status_is_refused() -> None:
    bad = {**DESIGN_EXAMPLE, "findings": [{**DESIGN_EXAMPLE["findings"][0], "status": "maybe"}]}
    with pytest.raises(ValidationError):
        CheckResult.model_validate(bad)
