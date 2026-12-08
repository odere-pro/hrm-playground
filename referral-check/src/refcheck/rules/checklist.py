"""The receiving unit's checklist (R-M2). Schema-checked; an unknown field stops the load."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from caseshared.errors import Detailed

CHECKLIST_PATH = Path(__file__).resolve().parents[3] / "rules" / "cardiology.yaml"
BAD_CHECKLIST = "bad_checklist"


class ChecklistError(Detailed, ValueError):
    """The checklist file cannot be trusted. The message names the cause."""


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Element(_Strict):
    element: str = Field(min_length=1)
    required: bool
    record: Literal["none", "medication", "lab"]
    absent_ok: bool
    max_lab_age_days: int | None = Field(default=None, gt=0)
    codes: tuple[str, ...] = ()


class Checklist(_Strict):
    schema_: Literal["refcheck-checklist"] = Field(alias="schema")
    version: str = Field(min_length=1)
    specialty: str = Field(min_length=1)
    elements: tuple[Element, ...] = Field(min_length=1)

    def names(self) -> tuple[str, ...]:
        return tuple(e.element for e in self.elements)


def load_checklist(path: Path = CHECKLIST_PATH) -> Checklist:
    """Load and check one checklist file, or raise `ChecklistError`."""
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        return Checklist.model_validate(data)
    except (OSError, yaml.YAMLError) as exc:
        raise ChecklistError("checklist unreadable", file=path.name, kind=type(exc).__name__) from None
    except ValidationError as exc:
        raise ChecklistError("checklist breaks its schema", file=path.name, errors=exc.error_count()) from None
