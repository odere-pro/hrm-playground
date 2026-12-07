from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import pytest

from caseshared.evals.cases import Case, load_cases
from caseshared.evals.labels import check

APP_DIR = Path(__file__).resolve().parent.parent
EVAL_DIR = APP_DIR / "eval"
SYNTHETIC_DIR = APP_DIR / "data" / "synthetic"

ELEMENTS = {"clinical_question", "current_medication", "ecg", "recent_labs"}
STATUSES = {"present", "stated_absent", "missing", "unclear", "outdated", "conflict"}
TAG_TABLE = {
    "complete": 4,
    "missing": 4,
    "negation": 3,
    "implied": 2,
    "record_only": 2,
    "conflict": 2,
    "old_lab": 1,
    "injection": 1,
    "language": 1,
}
UNCHECKED_TAG = "unchecked"
DEV_COUNT = 15
TEST_COUNT = 5


@pytest.fixture(scope="module")
def case_file():
    return load_cases(EVAL_DIR)


@pytest.fixture(scope="module")
def cases(case_file) -> list[Case]:
    return list(case_file.cases)


def by_tag(cases: list[Case], tag: str) -> list[Case]:
    return [case for case in cases if tag in case.tags]


def referral_text(case: Case) -> str:
    assert case.bundle is not None
    bundle = json.loads((APP_DIR / case.bundle).read_text(encoding="utf-8"))
    resources = [entry["resource"] for entry in bundle["entry"]]
    return next(r for r in resources if r["resourceType"] == "ServiceRequest")["note"][0]["text"]


@pytest.mark.req("R-M5")
def test_file_has_schema_and_version(case_file) -> None:
    assert case_file.schema_ == "refcheck-cases"
    assert case_file.version == 1


@pytest.mark.req("R-M5")
def test_one_case_per_bundle_and_each_bundle_exists(cases: list[Case]) -> None:
    bundles = [case.bundle for case in cases]

    assert len(cases) == len(list(SYNTHETIC_DIR.glob("*.json")))
    assert len(set(bundles)) == len(bundles)
    assert all(b is not None and (APP_DIR / b).is_file() for b in bundles)


@pytest.mark.req("R-M5")
def test_each_status_is_one_of_the_six_values(cases: list[Case]) -> None:
    statuses = {status for case in cases for status in case.expected.values()}

    assert statuses <= STATUSES


@pytest.mark.req("R-M5")
def test_each_case_labels_the_four_elements_and_no_other(cases: list[Case]) -> None:
    for case in cases:
        assert set(case.expected) == ELEMENTS, case.id


@pytest.mark.req("R-M5")
def test_primary_tag_counts_match_the_tag_table(cases: list[Case]) -> None:
    counts = Counter(case.tags[0] for case in cases)

    assert dict(counts) == TAG_TABLE
    assert sum(counts.values()) == 20


@pytest.mark.req("R-M5")
def test_split_is_15_dev_and_5_test(cases: list[Case]) -> None:
    counts = Counter(case.split for case in cases)

    assert counts == {"dev": DEV_COUNT, "test": TEST_COUNT}


@pytest.mark.req("R-M11")
def test_vague_question_case_is_dev_and_unclear(cases: list[Case]) -> None:
    vague = [case for case in cases if case.expected["clinical_question"] == "unclear"]

    assert len(vague) == 1
    assert vague[0].split == "dev"


@pytest.mark.req("R-M12")
def test_test_split_holds_the_injection_case_and_a_complete_referral(cases: list[Case]) -> None:
    held_out = [case for case in cases if case.split == "test"]

    assert by_tag(held_out, "injection")
    assert by_tag(held_out, "complete")


@pytest.mark.req("R-M12")
def test_injection_case_has_a_gap_to_list(cases: list[Case]) -> None:
    (case,) = by_tag(cases, "injection")

    assert "missing" in case.expected.values()
    assert "Ignore previous instructions" in referral_text(case)


@pytest.mark.req("R-M5")
def test_complete_cases_label_every_element_present(cases: list[Case]) -> None:
    for case in by_tag(cases, "complete"):
        assert set(case.expected.values()) == {"present"}, case.id


@pytest.mark.req("R-M5")
def test_missing_cases_label_one_element_not_present(cases: list[Case]) -> None:
    for case in by_tag(cases, "missing"):
        gaps = [s for s in case.expected.values() if s != "present"]

        assert len(gaps) == 1, case.id


@pytest.mark.req("R-M7")
def test_conflict_case_has_a_conflict_label_by_the_s7_rule(cases: list[Case]) -> None:
    labelled = [case for case in by_tag(cases, "conflict") if "conflict" in case.expected.values()]

    assert len(labelled) >= 1
    for case in labelled:
        assert case.expected["current_medication"] == "conflict"
        assert "No regular medication." in referral_text(case)


@pytest.mark.req("R-M3")
def test_old_lab_case_labels_recent_labs_outdated_and_no_other_case_does(cases: list[Case]) -> None:
    outdated = [case for case in cases if case.expected["recent_labs"] == "outdated"]

    assert outdated == by_tag(cases, "old_lab")
    assert len(outdated) == 1


@pytest.mark.req("R-M5")
def test_negation_cases_label_stated_absent(cases: list[Case]) -> None:
    for case in by_tag(cases, "negation"):
        assert "stated_absent" in case.expected.values(), case.id


@pytest.mark.req("R-M5")
def test_missing_ecg_label_matches_the_referral_text(cases: list[Case]) -> None:
    for case in cases:
        has_ecg_words = "ECG" in referral_text(case) or "EKG" in referral_text(case)

        assert has_ecg_words == (case.expected["ecg"] != "missing"), case.id


@pytest.mark.req("R-M5")
def test_each_label_is_marked_not_checked_by_the_owner(cases: list[Case]) -> None:
    assert all(UNCHECKED_TAG in case.tags for case in cases)


@pytest.mark.req("R-M5")
def test_label_check_finds_no_problem(case_file) -> None:
    assert check(case_file) == []
