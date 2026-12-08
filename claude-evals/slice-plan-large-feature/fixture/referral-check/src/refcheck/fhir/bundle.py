"""Read one synthetic FHIR R4 bundle into one `Referral`. `fhir.resources` types stay in this module."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from fhir.resources.R4B.bundle import Bundle
from fhir.resources.R4B.codeableconcept import CodeableConcept
from pydantic import BaseModel, ConfigDict, ValidationError

BAD_BUNDLE = "bad_bundle"


class BundleError(ValueError):
    """The bundle cannot become a Referral. The message names a cause, never bundle text."""


class _Frozen(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Medication(_Frozen):
    code: str
    status: str


class Lab(_Frozen):
    code: str
    taken: date


class Referral(_Frozen):
    referral_id: str
    patient_ref: str
    text: str
    medications: tuple[Medication, ...]
    labs: tuple[Lab, ...]
    conditions: tuple[str, ...]


def _code(concept: CodeableConcept | None) -> str:
    if concept is None or not concept.coding:
        return ""
    return str(concept.coding[0].code or "")


def _day(value: date | datetime | None) -> date | None:
    if isinstance(value, datetime):
        return value.date()
    return value


def _parse(data: dict[str, Any]) -> Bundle:
    if data.get("resourceType") != "Bundle":
        raise BundleError("not a Bundle")
    try:
        return Bundle.model_validate(data)
    except (ValidationError, ValueError, TypeError) as exc:
        raise BundleError(type(exc).__name__) from None


def load_referral(data: dict[str, Any]) -> Referral:
    """Return the one Referral in a bundle dict, or raise `BundleError`."""
    resources = [e.resource for e in (_parse(data).entry or []) if e.resource is not None]
    by_type: dict[str, list[Any]] = {}
    for r in resources:
        by_type.setdefault(r.get_resource_type(), []).append(r)
    requests = by_type.get("ServiceRequest", [])
    if len(requests) != 1:
        raise BundleError("expected one ServiceRequest")
    sr = requests[0]
    labs = tuple(
        Lab(code=_code(o.code), taken=day)
        for o in by_type.get("Observation", [])
        if (day := _day(o.effectiveDateTime)) is not None
    )
    return Referral(
        referral_id=str(sr.id or ""),
        patient_ref=str(sr.subject.reference if sr.subject else ""),
        text="\n".join(str(n.text) for n in (sr.note or []) if n.text),
        medications=tuple(
            Medication(code=_code(m.medicationCodeableConcept), status=str(m.status))
            for m in by_type.get("MedicationStatement", [])
        ),
        labs=labs,
        conditions=tuple(_code(c.code) for c in by_type.get("Condition", [])),
    )
