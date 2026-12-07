"""Quote check (R-M6, S15): a quote must sit in the masked text sent, outside instruction-like sentences."""

from __future__ import annotations

import re
from collections.abc import Sequence

from refcheck.extract.schema import ElementStatus

NEEDS_QUOTE = {"present", "stated_absent", "unclear"}
SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+|\n+")
SENTENCE_GAP = "\x00"
INSTRUCTION_LIKE = re.compile(
    r"\b(ignore|disregard|forget|override)\b.{0,40}\b(instructions?|prompts?|rules?)\b"
    r"|\b(mark|set|label|report|output|answer|treat)\b.{0,30}\b(complete|all present)\b"
    r"|\bsystem prompt\b|\byou (must|should|are now|will)\b|\bas an ai\b",
    re.IGNORECASE,
)


def _normal(text: str) -> str:
    return " ".join(text.split())


def _quote_ok(answer: ElementStatus, evidence_text: str) -> bool:
    if answer.status not in NEEDS_QUOTE:
        return True
    quote = _normal(answer.quote or "")
    return bool(quote) and quote in evidence_text


def _evidence_text(masked_text: str) -> str:
    sentences = (_normal(s) for s in SENTENCE_BREAK.split(masked_text))
    return SENTENCE_GAP.join(s for s in sentences if s and not INSTRUCTION_LIKE.search(s))


def check_quotes(answers: Sequence[ElementStatus], masked_text: str) -> tuple[ElementStatus, ...]:
    """Return new answers. A quote not in ``masked_text``, or only in an instruction-like sentence, gives `unclear`."""
    evidence_text = _evidence_text(masked_text)
    return tuple(
        a if _quote_ok(a, evidence_text) else ElementStatus(element=a.element, status="unclear", quote=None)
        for a in answers
    )
