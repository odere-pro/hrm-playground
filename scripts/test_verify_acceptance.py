"""Tests for the acceptance file and the verify status."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest
import yaml

from scripts import approve, verify_acceptance

pytestmark = pytest.mark.req("SH-VERIFY")

APP = "referral-check"
ROOT = Path(__file__).resolve().parent.parent
REQUIREMENTS = ROOT / APP / "spec" / "2-requirements.md"
ACCEPTANCE = ROOT / APP / "spec" / "acceptance.yaml"
TRACE = (
    "| ID | Verify | Tests | Eval | Status |\n|---|---|---|---|---|\n"
    "| R-M1 | test | 3 | - | traced |\n| R-M2 | test | 1 | - | traced |\n"
    "| R-S3 | test | 0 | - | not built |\n| R-S1 | test | 2 | - | traced |\n"
)


GNU_MAKE_RECIPE_FAILURE_EXIT = 2


def requirement_ids() -> set[str]:
    return set(re.findall(r"^\| (R-[MS]\d+) \|", REQUIREMENTS.read_text(encoding="utf-8"), re.MULTILINE))


def run_make_verify(*extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["make", "-s", "verify", f"APP={APP}", *extra], cwd=ROOT, capture_output=True, text=True, check=False
    )


def make_verify(*extra: str) -> int:
    return run_make_verify(*extra).returncode


def test_acceptance_has_one_entry_per_requirement_id() -> None:
    entries = yaml.safe_load(ACCEPTANCE.read_text(encoding="utf-8"))["requirements"]
    ids = [entry["id"] for entry in entries]
    assert len(ids) == 15
    assert sorted(ids) == sorted(requirement_ids())


def test_every_entry_has_given_when_then() -> None:
    entries = yaml.safe_load(ACCEPTANCE.read_text(encoding="utf-8"))["requirements"]
    assert all(entry["given"] and entry["when"] and entry["then"] for entry in entries)


def test_each_filled_approval_is_complete_with_a_role_and_a_date() -> None:
    entries = yaml.safe_load(ACCEPTANCE.read_text(encoding="utf-8"))["requirements"]
    filled = [e for e in entries if e["approved_by"] or e["approved_on"]]
    assert all(e["approved_by"] in approve.ROLES for e in filled)
    assert all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(e["approved_on"])) for e in filled)


def test_id_with_tests_and_no_approval_shows_intent_not_approved() -> None:
    report, unapproved = verify_acceptance.apply_intent(TRACE, {"R-M2"})
    assert "| R-M1 | test | 3 | - | intent not approved |" in report
    assert "| R-M2 | test | 1 | - | traced |" in report
    assert unapproved == ["R-M1", "R-S1"]


def test_id_without_tests_keeps_its_status() -> None:
    report, _ = verify_acceptance.apply_intent(TRACE, set())
    assert "| R-S3 | test | 0 | - | not built |" in report


def test_approval_needs_both_fields(tmp_path: Path) -> None:
    path = tmp_path / "acceptance.yaml"
    path.write_text(
        "requirements:\n"
        "  - {id: R-M1, approved_by: a, approved_on: '2026-01-01'}\n"
        "  - {id: R-M2, approved_by: a, approved_on: ''}\n",
        encoding="utf-8",
    )
    assert verify_acceptance.load_approved_ids(path) == {"R-M1"}


def _copy_with(tmp_path: Path, unapproved: set[str]) -> Path:
    data = yaml.safe_load(ACCEPTANCE.read_text(encoding="utf-8"))
    for entry in data["requirements"]:
        approved = entry["id"] not in unapproved
        entry["approved_by"] = "tester" if approved else ""
        entry["approved_on"] = "2026-12-08" if approved else ""
    target = tmp_path / APP / "spec" / "acceptance.yaml"
    target.parent.mkdir(parents=True)
    target.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return tmp_path


def test_strict_verify_exits_1_for_a_must_with_tests_and_no_approval(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = _copy_with(tmp_path, {"R-M1"})
    monkeypatch.chdir(ROOT)
    assert verify_acceptance.main(["--app", APP, "--strict"], root=root) == verify_acceptance.EXIT_UNAPPROVED


def test_strict_verify_exits_0_when_each_must_is_approved(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = _copy_with(tmp_path, set())
    monkeypatch.chdir(ROOT)
    assert verify_acceptance.main(["--app", APP, "--strict"], root=root) == verify_acceptance.EXIT_OK


def test_make_verify_passes_strict_to_the_script() -> None:
    makefile = (ROOT / "Makefile").read_text(encoding="utf-8")
    recipe = makefile.split("\nverify:", 1)[1].split("\n\n", 1)[0]
    assert "$(if $(STRICT),--strict,)" in recipe


def test_verify_without_strict_exits_0() -> None:
    assert make_verify() == 0


def test_check_target_does_not_use_strict() -> None:
    makefile = (ROOT / "Makefile").read_text(encoding="utf-8")
    check_block = makefile.split("\ncheck:", 1)[1].split("\nexport:", 1)[0]
    assert "STRICT" not in check_block
    assert "verify" not in check_block
