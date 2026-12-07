"""The output contract of one referral check (R-M8). Shape: `spec/3-design.md`, section Contracts."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict

Status = Literal["missing", "unclear", "conflict", "outdated", "present", "stated_absent"]
Source = Literal["rule", "ehr", "ai"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Finding(_Strict):
    element: str
    status: Status
    source: Source
    evidence: str | None = None
    ehr_hint: str | None = None


class Versions(_Strict):
    rules: str
    prompt: str
    model: str | None


class CheckResult(_Strict):
    referral_id: str
    specialty: str
    complete: bool
    degraded: bool
    findings: tuple[Finding, ...]
    versions: Versions


class CheckError(_Strict):
    """A check that produced no result. Holds a code only, never input text."""

    error_code: str
