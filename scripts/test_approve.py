"""Tests for the approval tool: a person approves acceptance intent in a terminal; an agent cannot."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
import yaml

from scripts import approve
from scripts.verify_acceptance import load_approved_ids

pytestmark = pytest.mark.req("SH-APPROVE")

APP = "demo-app"
DAY = "2026-12-08"
FILE = (
    "# Acceptance intent per requirement. A person fills approved_by and approved_on; no agent does.\n"
    "requirements:\n"
    "  - {id: R-M1, given: g1, when: w1, then: t1, approved_by: '', approved_on: ''}\n"
    "  - {id: R-M2, given: g2, when: w2, then: t2, approved_by: '', approved_on: ''}\n"
    "  - {id: R-M3, given: g3, when: w3, then: t3, approved_by: tester, approved_on: '2026-12-01'}\n"
)


@pytest.fixture
def root(tmp_path: Path) -> Path:
    spec = tmp_path / APP / "spec"
    spec.mkdir(parents=True)
    (spec / "acceptance.yaml").write_text(FILE, encoding="utf-8")
    return tmp_path


def answers(*keys: str) -> Iterator[str]:
    return iter(keys)


def run(root: Path, keys: Iterator[str], *, tty: bool = True, extra: list[str] | None = None) -> int:
    return approve.main(
        ["--app", APP, *(extra or [])],
        root=root,
        is_tty=lambda: tty,
        ask=lambda _prompt: next(keys),
        today=lambda: DAY,
    )


def entries(root: Path) -> list[dict[str, str]]:
    data = yaml.safe_load((root / APP / "spec" / "acceptance.yaml").read_text(encoding="utf-8"))
    return list(data["requirements"])


def test_refuses_without_a_terminal_and_changes_nothing(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run(root, answers(), tty=False) == approve.EXIT_NO_PERSON
    assert (root / APP / "spec" / "acceptance.yaml").read_text(encoding="utf-8") == FILE
    assert "a person" in capsys.readouterr().err


def test_approve_and_skip_fill_only_the_approved_entry(root: Path) -> None:
    assert run(root, answers("a", "s")) == approve.EXIT_OK
    by_id = {e["id"]: e for e in entries(root)}
    assert (by_id["R-M1"]["approved_by"], by_id["R-M1"]["approved_on"]) == ("tester", DAY)
    assert (by_id["R-M2"]["approved_by"], by_id["R-M2"]["approved_on"]) == ("", "")


def test_only_pending_entries_are_asked(root: Path) -> None:
    asked: list[str] = []
    keys = answers("a", "a")

    def record(prompt: str) -> str:
        asked.append(prompt)
        return next(keys)

    approve.main(["--app", APP], root=root, is_tty=lambda: True, ask=record, today=lambda: DAY)
    assert len(asked) == 2
    assert {e["id"]: e["approved_on"] for e in entries(root)}["R-M3"] == "2026-12-01"


def test_quit_keeps_the_answers_given_before_it(root: Path) -> None:
    assert run(root, answers("a", "q")) == approve.EXIT_OK
    assert load_approved_ids(root / APP / "spec" / "acceptance.yaml") == {"R-M1", "R-M3"}


def test_unknown_key_asks_again(root: Path) -> None:
    assert run(root, answers("x", "a", "s")) == approve.EXIT_OK
    assert load_approved_ids(root / APP / "spec" / "acceptance.yaml") == {"R-M1", "R-M3"}


def test_role_option_sets_approved_by(root: Path) -> None:
    run(root, answers("a", "s"), extra=["--role", "owner"])
    assert entries(root)[0]["approved_by"] == "owner"


def test_unknown_role_is_refused(root: Path) -> None:
    assert run(root, answers(), extra=["--role", "Anna"]) == approve.EXIT_ERROR
    assert (root / APP / "spec" / "acceptance.yaml").read_text(encoding="utf-8") == FILE


def test_file_keeps_its_header_and_fields_after_a_write(root: Path) -> None:
    run(root, answers("a", "a"))
    text = (root / APP / "spec" / "acceptance.yaml").read_text(encoding="utf-8")
    assert text.startswith("# Acceptance intent per requirement.")
    assert all(set(e) == {"id", "given", "when", "then", "approved_by", "approved_on"} for e in entries(root))


def test_missing_file_exits_with_error(tmp_path: Path) -> None:
    assert run(tmp_path, answers()) == approve.EXIT_ERROR


def test_nothing_pending_says_so_and_exits_ok(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    run(root, answers("a", "a"))
    assert run(root, answers()) == approve.EXIT_OK
    assert "0 pending" in capsys.readouterr().out


def test_all_option_asks_each_entry_and_not_approved_clears_an_earlier_approval(root: Path) -> None:
    assert run(root, answers("a", "s", "n"), extra=["--all"]) == approve.EXIT_OK
    assert load_approved_ids(root / APP / "spec" / "acceptance.yaml") == {"R-M1"}
    assert {e["id"]: e["approved_by"] for e in entries(root)}["R-M3"] == ""


def test_all_option_skip_keeps_an_earlier_approval(root: Path) -> None:
    run(root, answers("s", "s", "s"), extra=["--all"])
    assert load_approved_ids(root / APP / "spec" / "acceptance.yaml") == {"R-M3"}


def test_not_approved_ids_are_listed_at_the_end(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert run(root, answers("n", "a")) == approve.EXIT_OK
    out = capsys.readouterr().out
    assert "1 not approved" in out
    assert "not approved: R-M1" in out
    assert load_approved_ids(root / APP / "spec" / "acceptance.yaml") == {"R-M2", "R-M3"}


def test_prompt_names_the_not_approved_key(root: Path) -> None:
    prompts: list[str] = []
    keys = answers("q")

    def record(prompt: str) -> str:
        prompts.append(prompt)
        return next(keys)

    approve.main(["--app", APP], root=root, is_tty=lambda: True, ask=record, today=lambda: DAY)
    assert "[n] not approved" in prompts[0]


def test_all_option_shows_the_current_approval(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    run(root, answers("q"), extra=["--all"])
    run(root, answers("s", "s", "q"), extra=["--all"])
    assert "now: approved by tester on 2026-12-01" in capsys.readouterr().out


def test_all_option_quit_keeps_earlier_approvals(root: Path) -> None:
    run(root, answers("q"), extra=["--all"])
    assert load_approved_ids(root / APP / "spec" / "acceptance.yaml") == {"R-M3"}
