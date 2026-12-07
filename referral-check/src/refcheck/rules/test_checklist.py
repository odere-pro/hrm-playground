"""R-M2: the checklist file is schema-checked; an unknown field stops the check."""

from __future__ import annotations

import dataclasses
import re
from pathlib import Path

import pytest
import yaml

from refcheck.contracts import CheckError
from refcheck.rules.checklist import CHECKLIST_PATH, ChecklistError, load_checklist
from refcheck.testkit import fake_deps, fixture_path
from refcheck.wiring import check_bundle

pytestmark = pytest.mark.req("R-M2")
EXPECTED_ELEMENTS = 4
EXPECTED_MAX_LAB_AGE_DAYS = 90
EXPECTED_CODES = 8
EXPECTED_GENERATED_LABS = 3


def _write(tmp_path: Path, data: object) -> Path:
    path = tmp_path / "checklist.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def test_checklist_file_loads_with_its_version() -> None:
    assert load_checklist(CHECKLIST_PATH).version == "cardiology-v1"


def test_unknown_field_in_checklist_stops_the_check(tmp_path: Path) -> None:
    data = yaml.safe_load(CHECKLIST_PATH.read_text(encoding="utf-8"))
    data["elements"][0]["urgency"] = "high"
    deps = dataclasses.replace(fake_deps(tmp_path), checklist_path=_write(tmp_path, data))
    assert check_bundle(fixture_path("sr-001"), deps) == CheckError(error_code="bad_checklist")


def test_checklist_holds_the_documented_fields() -> None:
    checklist = load_checklist(CHECKLIST_PATH)
    by_name = {e.element: e for e in checklist.elements}
    assert sorted(by_name) == ["clinical_question", "current_medication", "ecg", "recent_labs"]
    assert len(checklist.elements) == EXPECTED_ELEMENTS
    assert by_name["recent_labs"].max_lab_age_days == EXPECTED_MAX_LAB_AGE_DAYS
    assert len(by_name["recent_labs"].codes) == EXPECTED_CODES
    assert {n: e.absent_ok for n, e in by_name.items()} == {
        "clinical_question": False,
        "current_medication": True,
        "ecg": True,
        "recent_labs": False,
    }


def test_lab_codes_of_the_synthetic_generator_are_checklist_codes() -> None:
    generator = (CHECKLIST_PATH.parents[1] / "data" / "generate.py").read_text(encoding="utf-8")
    generated = set(re.findall(r'^\s+\("(\d+-\d)", "[^"]+ in Serum or Plasma"', generator, re.MULTILINE))
    labs = {e.element: e for e in load_checklist(CHECKLIST_PATH).elements}["recent_labs"]
    assert len(generated) == EXPECTED_GENERATED_LABS
    assert generated <= set(labs.codes)


@pytest.mark.parametrize(
    "change",
    [{"elements": []}, {"version": ""}, {"elements": [{"element": "ecg"}]}],
)
def test_incomplete_checklist_is_refused(tmp_path: Path, change: dict[str, object]) -> None:
    data = {**yaml.safe_load(CHECKLIST_PATH.read_text(encoding="utf-8")), **change}
    with pytest.raises(ChecklistError):
        load_checklist(_write(tmp_path, data))


def test_not_yaml_mapping_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ChecklistError):
        load_checklist(_write(tmp_path, ["a"]))
