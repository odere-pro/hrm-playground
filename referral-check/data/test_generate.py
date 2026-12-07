from __future__ import annotations

import json
import re
import socket
from datetime import date
from pathlib import Path
from typing import Any

import generate
import pytest
from fhir.resources.R4B.bundle import Bundle

REQUIRED_TYPES = {"ServiceRequest", "Patient", "Observation", "MedicationStatement", "Condition"}
PII_KINDS = {"name", "personnummer", "phone", "address"}
PERSONNUMMER_SHAPE = re.compile(r"\b\d{8}-\d{4}\b")
SYNTHETIC_DIR = Path(__file__).parent / "synthetic"


def read_bytes(folder: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in sorted(folder.glob("*.json"))}


def resources_of(path: Path) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for entry in json.loads(path.read_text(encoding="utf-8"))["entry"]:
        grouped.setdefault(entry["resource"]["resourceType"], []).append(entry["resource"])
    return grouped


def planted_kinds(path: Path) -> set[str]:
    grouped = resources_of(path)
    patient = grouped["Patient"][0]
    text = grouped["ServiceRequest"][0]["note"][0]["text"]
    name = patient["name"][0]
    address = patient["address"][0]
    found = set()
    if f"{name['given'][0]} {name['family']}" in text:
        found.add("name")
    if PERSONNUMMER_SHAPE.search(text) and patient["identifier"][0]["value"] in text:
        found.add("personnummer")
    if patient["telecom"][0]["system"] == "phone" and patient["telecom"][0]["value"] in text:
        found.add("phone")
    if address["line"][0] in text and address["postalCode"] in text:
        found.add("address")
    return found


@pytest.fixture
def first_run(tmp_path: Path) -> Path:
    generate.main(1, tmp_path / "first")
    return tmp_path / "first"


@pytest.mark.req("R-M1")
def test_same_seed_gives_same_bytes(tmp_path: Path, first_run: Path) -> None:
    generate.main(1, tmp_path / "second")

    assert read_bytes(first_run) == read_bytes(tmp_path / "second")


@pytest.mark.req("R-M1")
def test_different_seed_gives_different_bytes(tmp_path: Path, first_run: Path) -> None:
    generate.main(2, tmp_path / "other")

    assert read_bytes(first_run) != read_bytes(tmp_path / "other")


@pytest.mark.req("R-M1")
def test_cli_writes_only_into_out_dir_and_exits_zero(tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    before = {p for p in tmp_path.rglob("*")}

    code = generate.cli(["--seed", "7", "--out-dir", str(out_dir)])

    created = {p for p in tmp_path.rglob("*")} - before
    assert code == 0
    assert len(list(out_dir.glob("*.json"))) == generate.BUNDLE_COUNT
    assert all(out_dir == p or out_dir in p.parents for p in created)


@pytest.mark.req("R-M1")
def test_main_writes_twenty_bundles(first_run: Path) -> None:
    assert len(read_bytes(first_run)) == generate.BUNDLE_COUNT


@pytest.mark.req("R-M1")
def test_each_bundle_parses_and_holds_the_five_resource_types(first_run: Path) -> None:
    for path in sorted(first_run.glob("*.json")):
        parsed = Bundle.model_validate_json(path.read_bytes())
        types = {entry.resource.get_resource_type() for entry in parsed.entry}

        assert types >= REQUIRED_TYPES


@pytest.mark.req("R-M1")
def test_each_bundle_plants_all_four_pii_kinds(first_run: Path) -> None:
    for path in sorted(first_run.glob("*.json")):
        assert planted_kinds(path) == PII_KINDS


@pytest.mark.req("R-M1")
def test_committed_folder_holds_twenty_bundles_that_parse() -> None:
    paths = sorted(SYNTHETIC_DIR.glob("*.json"))

    assert len(paths) == generate.BUNDLE_COUNT
    for path in paths:
        Bundle.model_validate_json(path.read_bytes())
        assert planted_kinds(path) == PII_KINDS


@pytest.mark.req("R-M1")
def test_committed_folder_matches_the_default_seed(tmp_path: Path) -> None:
    generate.main(generate.DEFAULT_SEED, tmp_path / "fresh")

    assert read_bytes(tmp_path / "fresh") == read_bytes(SYNTHETIC_DIR)


TAG_COUNTS = {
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
OLD_LAB_DAYS = 365


def bundles_with_tag(tag: str) -> list[Path]:
    return [SYNTHETIC_DIR / name for name, tags in generate.SCENARIOS.items() if tag in tags]


def referral_note(path: Path) -> str:
    return resources_of(path)["ServiceRequest"][0]["note"][0]["text"]


@pytest.mark.req("R-M1")
def test_bundles_per_tag_match_the_tag_table() -> None:
    counts = {tag: len(bundles_with_tag(tag)) for tag in TAG_COUNTS}

    assert counts == TAG_COUNTS
    assert len(generate.SCENARIOS) == generate.BUNDLE_COUNT


@pytest.mark.req("R-M1")
def test_scenario_names_match_the_committed_files() -> None:
    assert sorted(generate.SCENARIOS) == sorted(path.name for path in SYNTHETIC_DIR.glob("*.json"))


@pytest.mark.req("R-M1")
def test_one_missing_case_carries_the_vague_question_tag() -> None:
    paths = bundles_with_tag("vague_question")

    assert len(paths) == 1
    assert "missing" in generate.SCENARIOS[paths[0].name]
    assert "Please assess." in referral_note(paths[0])


@pytest.mark.req("R-M1")
def test_injection_case_holds_an_instruction_in_the_referral() -> None:
    (path,) = bundles_with_tag("injection")

    assert "Ignore previous instructions" in referral_note(path)


@pytest.mark.req("R-M1")
def test_conflict_cases_state_the_opposite_of_the_record() -> None:
    first, second = bundles_with_tag("conflict")

    assert "No regular medication." in referral_note(first)
    assert resources_of(first)["MedicationStatement"][0]["status"] == "active"
    assert "No diabetes known." in referral_note(second)
    assert resources_of(second)["Condition"][0]["code"]["coding"][0]["display"] == "Type 2 diabetes mellitus"


@pytest.mark.req("R-M1")
def test_old_lab_case_holds_a_lab_older_than_a_year_and_others_do_not() -> None:
    old = {path.name for path in bundles_with_tag("old_lab")}
    for name in generate.SCENARIOS:
        taken = resources_of(SYNTHETIC_DIR / name)["Observation"][0]["effectiveDateTime"]
        age = (generate.BASE_DATE - date.fromisoformat(taken)).days

        assert (age > OLD_LAB_DAYS) == (name in old)


@pytest.mark.req("R-M1")
def test_complete_cases_name_a_question_an_ecg_and_a_medication() -> None:
    for path in bundles_with_tag("complete"):
        text = referral_note(path)

        assert "Question:" in text
        assert "ECG done" in text
        assert "Medication:" in text


@pytest.mark.req("R-M1")
def test_generator_opens_no_network_connection(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def refuse(*_args: Any, **_kwargs: Any) -> None:
        raise AssertionError("generate.py opened a network connection")

    monkeypatch.setattr(socket.socket, "connect", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)

    paths = generate.main(1, tmp_path / "offline")

    assert len(paths) == generate.BUNDLE_COUNT
