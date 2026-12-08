from __future__ import annotations

import json
from pathlib import Path

import pytest
import realism
from fhir.resources.R4B.bundle import Bundle

from scripts import profile_check, profile_measure

pytestmark = pytest.mark.req("SH-PROFILE")

APP_DIR = Path(__file__).resolve().parents[1]
REALISM_DIR = Path(__file__).parent / "synthetic" / "realism"
EVAL_DIR = Path(__file__).parent / "synthetic"


def read_bytes(folder: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in sorted(folder.glob("*.json"))}


def test_same_seed_gives_the_same_bytes(tmp_path: Path) -> None:
    realism.main(realism.DEFAULT_SEED, tmp_path / "a")
    realism.main(realism.DEFAULT_SEED, tmp_path / "b")
    assert read_bytes(tmp_path / "a") == read_bytes(tmp_path / "b")


def test_committed_set_matches_the_generator(tmp_path: Path) -> None:
    realism.main(realism.DEFAULT_SEED, tmp_path)
    assert read_bytes(tmp_path) == read_bytes(REALISM_DIR)


def test_each_bundle_is_valid_fhir_r4() -> None:
    paths = sorted(REALISM_DIR.glob("*.json"))
    assert len(paths) == realism.BUNDLE_COUNT
    for path in paths:
        Bundle.model_validate(json.loads(path.read_text(encoding="utf-8")))


def test_realism_ids_do_not_clash_with_the_eval_set() -> None:
    def ids(folder: Path) -> set[str]:
        return {json.loads(p.read_text(encoding="utf-8"))["id"] for p in folder.glob("*.json")}

    assert ids(REALISM_DIR).isdisjoint(ids(EVAL_DIR))


def test_eval_set_is_unchanged_by_the_realism_set() -> None:
    sets = profile_measure.collect_sets(APP_DIR)
    assert len(sets["eval"]) == 20
    assert len(sets["realism"]) == realism.BUNDLE_COUNT


def test_realism_set_covers_each_profile_field(capsys: pytest.CaptureFixture[str]) -> None:
    code = profile_check.main(["--app", APP_DIR.name], root=APP_DIR.parent)
    out = capsys.readouterr().out
    assert code == profile_check.EXIT_OK, out
    assert "coverage: 6 of 6 (realism set)" in out
