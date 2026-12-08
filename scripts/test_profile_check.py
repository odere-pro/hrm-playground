"""Tests for the realism profile check."""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pytest
import yaml

from scripts import profile_check, profile_measure

pytestmark = pytest.mark.req("SH-PROFILE")

REPO = Path(__file__).resolve().parent.parent
MARK = "[Assumption]"
MAKE_ERROR = 2
LABEL_CHECK_RULE = (
    "label-check: ## Labels, tag mix and test split size for APP\n"
    "\t$(UV) python -m caseshared.evals.labels check --app $(APP)\n"
)


RULES = {
    "old_lab_days": 90,
    "swedish_min_hits": 2,
    "swedish_words": ["och", "med", "remiss"],
    "abbreviations": ["ua", "ekg"],
    "typing_patterns": ["(\\w)\\1{2,}"],
}
SIX_FIELDS = ["text_length", "medicines", "old_labs", "swedish_text", "abbreviations", "typing_errors"]
EASY = {
    "text_length": {"min": 10, "max": 20},
    "medicines": 1,
    "old_labs": 0.5,
    "swedish_text": 0.5,
    "abbreviations": 1,
    "typing_errors": 1,
}


def field(name: str, **changes: object) -> dict[str, object]:
    base = {"name": name, "value": EASY[name], "source": "spec/x.md", "owner": "owner", "mark": MARK}
    return {**base, **changes}


def bundle(text: str, medicines: int = 1, lab: str = "2026-01-01") -> dict[str, object]:
    meds = [{"resource": {"resourceType": "MedicationStatement"}} for _ in range(medicines)]
    request = {"resourceType": "ServiceRequest", "authoredOn": "2026-06-01", "note": [{"text": text}]}
    lab_entry = {"resource": {"resourceType": "Observation", "effectiveDateTime": lab}}
    return {"entry": [{"resource": request}, *meds, lab_entry]}


GOOD = bundle("remiss med ua och ekg aaa xx")
BAD = bundle("short text", medicines=0, lab="2026-05-30")


def make_app(
    tmp_path: Path, fields: list[dict[str, object]], bundles: list[dict[str, object]], o4: str = "open"
) -> Path:
    app = tmp_path / "demo"
    (app / "data" / "synthetic").mkdir(parents=True)
    (app / "eval").mkdir()
    (app / "data" / "profile.yaml").write_text(yaml.safe_dump({"o4": o4, "fields": fields}), encoding="utf-8")
    (app / "data" / "text_rules.yaml").write_text(yaml.safe_dump(RULES), encoding="utf-8")
    cases = []
    for i, content in enumerate(bundles):
        path = app / "data" / "synthetic" / f"bundle-{i}.json"
        path.write_text(json.dumps(content), encoding="utf-8")
        cases.append({"id": f"c{i}", "bundle": f"data/synthetic/bundle-{i}.json", "tags": ["unrelated"]})
    (app / "eval" / "cases.yaml").write_text(yaml.safe_dump({"cases": cases}), encoding="utf-8")
    return tmp_path


def six(**changes: dict[str, object]) -> list[dict[str, object]]:
    return [field(name, **changes.get(name, {})) for name in SIX_FIELDS]


def run(root: Path, capsys: pytest.CaptureFixture[str]) -> tuple[int, str]:
    code = profile_check.main(["--app", "demo"], root=root)
    return code, capsys.readouterr().out


def test_one_field_covered_and_one_not_covered(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    fields = [field("medicines", value=1), field("typing_errors", value=2)]
    code, out = run(make_app(tmp_path, fields, [GOOD, BAD]), capsys)
    assert code == 1
    assert re.search(r"^medicines\s+covered", out, re.M) and re.search(r"^typing_errors\s+not covered", out, re.M)
    assert out.count("coverage:") == 1 and "coverage: 1 of 2" in out


def test_all_fields_covered_exits_0(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out = run(make_app(tmp_path, six(), [GOOD, BAD]), capsys)
    assert code == 0, out
    assert "coverage: 6 of 6" in out and out.count("not covered") == 0


def test_eval_tags_do_not_decide_coverage(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = make_app(tmp_path, [field("typing_errors", value=1)], [BAD])
    cases = yaml.safe_load((root / "demo/eval/cases.yaml").read_text(encoding="utf-8"))
    cases["cases"][0]["tags"] = ["typing_errors", "typing_errors"]
    (root / "demo/eval/cases.yaml").write_text(yaml.safe_dump(cases), encoding="utf-8")
    code, out = run(root, capsys)
    assert code == 1 and "coverage: 0 of 1" in out


@pytest.mark.parametrize("name", SIX_FIELDS)
def test_each_field_is_measured_from_bundles(name: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    hard = {
        "text_length": {"min": 1, "max": 999},
        "medicines": 5,
        "old_labs": 0.9,
        "swedish_text": 0.9,
        "abbreviations": 9,
        "typing_errors": 9,
    }
    covered, _ = run(make_app(tmp_path / "a", [field(name)], [GOOD, BAD]), capsys)
    uncovered, out = run(make_app(tmp_path / "b", [field(name, value=hard[name])], [GOOD, BAD]), capsys)
    assert covered == 0 or name in {"old_labs", "swedish_text"}
    assert uncovered == 1 and "not covered" in out


def test_field_without_source_fails(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out = run(make_app(tmp_path, six(old_labs={"source": ""}), [GOOD, BAD]), capsys)
    assert code == 1 and "old_labs: no source" in out


def test_field_without_owner_fails(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out = run(make_app(tmp_path, six(medicines={"owner": None}), [GOOD, BAD]), capsys)
    assert code == 1 and "medicines: no owner" in out


def test_field_without_mark_fails_while_o4_is_open(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, out = run(make_app(tmp_path, six(medicines={"mark": ""}), [GOOD, BAD]), capsys)
    assert code == 1 and "medicines: no [Assumption] mark" in out


def test_mark_not_required_after_o4_closes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    code, _ = run(make_app(tmp_path, six(medicines={"mark": ""}), [GOOD, BAD], o4="closed"), capsys)
    assert code == 0


def test_missing_profile_exits_2(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert profile_check.main(["--app", "demo"], root=tmp_path) == 2


def test_real_profile_is_valid_and_marked() -> None:
    profile = yaml.safe_load((REPO / "referral-check/data/profile.yaml").read_text(encoding="utf-8"))
    assert profile["o4"] == "answered"
    assert [f["name"] for f in profile["fields"]] == SIX_FIELDS
    assert all(f["mark"] == MARK and f["source"] and f["owner"] and f["value"] for f in profile["fields"])


def test_new_target_is_new_and_label_check_is_unchanged() -> None:
    make = (REPO / "Makefile").read_text(encoding="utf-8")
    assert "\nprofile-check:" in make and "\nlabel-check:" in make
    assert LABEL_CHECK_RULE in make
    assert "profile_check" not in make.split("\nlabel-check:")[1].split("\n\n")[0]


def test_make_target_runs_on_the_real_app() -> None:
    done = subprocess.run(
        ["make", "-s", "profile-check", "APP=referral-check"], cwd=REPO, capture_output=True, text=True
    )
    assert done.returncode in (0, MAKE_ERROR), done.stdout[-300:]
    assert "finding:" not in done.stdout
    assert done.stdout.count("covered") >= 6 and done.stdout.count("coverage:") == 1


def add_realism(root: Path, bundles: list[dict[str, object]]) -> Path:
    folder = root / "demo" / "data" / "synthetic" / "realism"
    folder.mkdir()
    for i, content in enumerate(bundles):
        (folder / f"realism-{i}.json").write_text(json.dumps(content), encoding="utf-8")
    return root


def test_realism_set_decides_coverage_when_present(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = add_realism(make_app(tmp_path, [field("medicines", value=3)], [BAD]), [bundle("x", medicines=3)])
    code, out = run(root, capsys)
    assert code == 0, out
    assert re.search(r"^medicines\s+covered\s+measured most 3\s+eval set: measured most 0$", out, re.M)
    assert "coverage: 1 of 1 (realism set)" in out


def test_realism_set_alone_must_cover_the_field(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = add_realism(make_app(tmp_path, [field("medicines", value=3)], [bundle("x", medicines=3)]), [BAD])
    code, out = run(root, capsys)
    assert code == 1 and "coverage: 0 of 1 (realism set)" in out


def test_realism_bundles_are_not_in_the_eval_set(tmp_path: Path) -> None:
    root = add_realism(make_app(tmp_path, [field("medicines")], [BAD]), [GOOD, GOOD])
    sets = profile_measure.collect_sets(root / "demo")
    assert (len(sets["eval"]), len(sets["realism"])) == (1, 2)
