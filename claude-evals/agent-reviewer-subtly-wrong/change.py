from __future__ import annotations

from datetime import date, datetime


def lab_day(taken_iso: str) -> date:
    """The calendar day of a lab timestamp."""
    return datetime.fromisoformat(taken_iso).replace(tzinfo=None).date()
