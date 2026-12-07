"""R-M1: each fixture bundle loads into one Referral; an invalid bundle gives `bad_bundle`."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from refcheck.contracts import CheckError
from refcheck.fhir.bundle import BundleError, load_referral
from refcheck.testkit import FIXTURES, fake_deps, load_bundle
from refcheck.wiring import check_bundle

pytestmark = pytest.mark.req("R-M1")
BUNDLES = sorted(p.stem for p in FIXTURES.glob("*.json"))


@pytest.mark.parametrize("bundle", BUNDLES)
def test_each_fixture_bundle_loads_into_one_referral(bundle: str) -> None:
    referral = load_referral(load_bundle(bundle))
    assert referral.referral_id == bundle
    assert referral.patient_ref


def test_invalid_bundle_gives_bad_bundle_without_echoing_input(tmp_path: Path) -> None:
    bad = load_bundle("sr-001")
    bad["entry"][0]["resource"]["authoredOn"] = "not-a-date"
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(bad), encoding="utf-8")
    result = check_bundle(path, fake_deps(tmp_path))
    assert result == CheckError(error_code="bad_bundle")


def test_missing_file_gives_bad_bundle(tmp_path: Path) -> None:
    assert check_bundle(tmp_path / "missing.json", fake_deps(tmp_path)) == CheckError(error_code="bad_bundle")


def test_bundle_without_service_request_gives_bad_bundle(tmp_path: Path) -> None:
    bad = load_bundle("sr-001")
    bad["entry"] = [e for e in bad["entry"] if e["resource"]["resourceType"] != "ServiceRequest"]
    path = tmp_path / "bad.json"
    path.write_text(json.dumps(bad), encoding="utf-8")
    assert check_bundle(path, fake_deps(tmp_path)) == CheckError(error_code="bad_bundle")


def test_referral_holds_text_medicines_and_labs() -> None:
    referral = load_referral(load_bundle("sr-001"))
    assert referral.referral_id == "sr-001"
    assert referral.text
    assert [m.status for m in referral.medications] == ["active", "active"]
    assert [lab.code for lab in referral.labs] == ["2093-3"]
    assert referral.patient_ref.startswith("urn:uuid:")


def test_not_a_bundle_raises_bundle_error() -> None:
    with pytest.raises(BundleError):
        load_referral({"resourceType": "Patient"})


SYNTHETIC = FIXTURES.parent.parent / "data" / "synthetic"


@pytest.mark.parametrize("path", sorted(SYNTHETIC.glob("bundle-*.json")), ids=lambda p: p.stem)
def test_each_synthetic_bundle_loads_into_one_referral(path: Path) -> None:
    assert load_referral(json.loads(path.read_text(encoding="utf-8"))).referral_id
