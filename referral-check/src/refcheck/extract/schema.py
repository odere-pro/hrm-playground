"""The closed output schema of the extract step (R-M5): a status and an exact quote per checklist element."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict

TextStatus = Literal["present", "stated_absent", "missing", "unclear"]


class ElementStatus(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    element: str
    status: TextStatus
    quote: str | None = None


class ExtractResult(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    elements: list[ElementStatus]
