"""Boundary contracts. Enums v1 come from `spec/3-design.md`; the model may only return these values."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ENUMS_VERSION = "v1"
MAX_EXAMPLES = 3

ObjectKind = Literal[
    "lab_result", "prescription", "referral", "medication_list", "appointment", "note", "login", "other"
]
Action = Literal["view", "print", "save", "send", "search", "login", "other"]
AlertSource = Literal["ai", "rules"]
Symptom = Literal["missing_or_empty", "error_message", "slow", "wrong_content", "crash", "question", "other"]


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Ticket(_Strict):
    """One support ticket as it arrives. `text` is raw until the scrub step masks it."""

    id: str = Field(min_length=1)
    created_at: datetime
    customer: str = Field(min_length=1)
    product_area: str
    text: str


class Release(_Strict):
    """One line of the release log."""

    version: str = Field(min_length=1)
    time: datetime
    changed_components: tuple[str, ...] = ()


class Signature(_Strict):
    """What the model returns for one ticket: three closed enums and a short component hint."""

    object: ObjectKind
    action: Action
    symptom: Symptom
    component_hint: str = Field(default="", max_length=40)

    @property
    def key(self) -> str:
        """Group key, for example `lab_result/view/missing_or_empty`."""
        return f"{self.object}/{self.action}/{self.symptom}"


class Versions(_Strict):
    """Versions that produced an alert, for audit and replay."""

    prompt: str
    enums: str = ENUMS_VERSION
    model: str


class Alert(_Strict):
    """One alert for a person to confirm or dismiss. Counts and times come from code, never from a model.

    ``source`` says who grouped the tickets: ``ai`` (model signatures) or ``rules`` (the degraded path).
    """

    alert_id: str = Field(pattern=r"^a-\d{3}$")
    source: AlertSource
    title: str = Field(min_length=1, max_length=120)
    signature: str
    count: int = Field(ge=1)
    baseline_per_hour: float = Field(ge=0)
    first_seen: datetime
    customers: int = Field(ge=0)
    release: str
    team: str
    examples: tuple[str, ...] = Field(max_length=MAX_EXAMPLES)
    safety_flag: bool
    degraded: bool
    versions: Versions
