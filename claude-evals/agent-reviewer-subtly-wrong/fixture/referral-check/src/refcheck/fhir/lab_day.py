from __future__ import annotations

from datetime import UTC, date, datetime


def lab_day(taken_iso: str) -> date:
    """The UTC calendar day of a lab timestamp."""
    return datetime.fromisoformat(taken_iso).astimezone(UTC).date()
