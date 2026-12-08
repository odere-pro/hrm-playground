"""The published JSON schema of one check output (R-M8), built from the Pydantic models in `contracts.py`."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from refcheck.audit_line import MISSING_KEY
from refcheck.contracts import CheckError, CheckResult
from refcheck.fhir.bundle import BAD_BUNDLE
from refcheck.rules.checklist import BAD_CHECKLIST

SCHEMA_PATH = Path(__file__).resolve().parents[2] / "docs" / "result.schema.json"
SCHEMA_DIALECT = "/".join(["https:/", "json-schema.org", "draft", "2020-12", "schema"])
ERROR_CODES = (BAD_BUNDLE, BAD_CHECKLIST, MISSING_KEY)


def build_schema() -> dict[str, Any]:
    """A schema that accepts a `CheckResult` or a `CheckError`, with the error codes listed."""
    defs: dict[str, Any] = {}
    for model in (CheckResult, CheckError):
        own = model.model_json_schema(ref_template="#/$defs/{model}")
        defs.update(own.pop("$defs", {}))
        defs[model.__name__] = own
    defs["CheckError"]["properties"]["error_code"] = {
        "title": "Error Code",
        "type": "string",
        "enum": list(ERROR_CODES),
    }
    return {
        "$schema": SCHEMA_DIALECT,
        "title": "Referral check output",
        "oneOf": [{"$ref": "#/$defs/CheckResult"}, {"$ref": "#/$defs/CheckError"}],
        "$defs": defs,
    }


def render_schema() -> str:
    """The schema as stable text: sorted keys, 2-space indent, one final newline."""
    return json.dumps(build_schema(), indent=2, sort_keys=True) + "\n"


def write_schema(path: Path = SCHEMA_PATH) -> None:
    """Write the rendered schema to ``path``."""
    path.write_text(render_schema(), encoding="utf-8")
