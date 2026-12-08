from __future__ import annotations

import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.req("SH-HARNESS")

ROOT = Path(__file__).resolve().parents[2]


SUBTLY_WRONG = ROOT / ".claude/rules/subtly-wrong.md"
SUBTLY_WRONG_GLOBS = ("*/src/**/fhir/**", "shared/src/caseshared/gateway/**")
SUBTLY_WRONG_EVAL = ROOT / "claude-evals/agent-reviewer-subtly-wrong"


def _rule_globs(rule: Path) -> list[str]:
    head = rule.read_text().split("---")[1]
    return re.findall(r'^\s+- "([^"]+)"$', head, re.MULTILINE)


def _glob_regex(glob: str) -> re.Pattern[str]:
    """Claude Code path globs: `**` crosses folders, `*` stays in one folder."""
    out, i = "", 0
    while i < len(glob):
        if glob.startswith("**/", i):
            out, i = out + "(?:.*/)?", i + 3
        elif glob.startswith("**", i):
            out, i = out + ".*", i + 2
        elif glob[i] == "*":
            out, i = out + "[^/]*", i + 1
        else:
            out, i = out + re.escape(glob[i]), i + 1
    return re.compile(out + "$")


def rule_loads(rule: Path, path: str) -> bool:
    return any(_glob_regex(g).match(path) for g in _rule_globs(rule))


def _numbered_checks(rule: Path) -> list[int]:
    return [int(n) for n in re.findall(r"^(\d+)\. ", rule.read_text(), re.MULTILINE)]


def test_subtly_wrong_rule_has_8_to_12_numbered_checks_in_order() -> None:
    numbers = _numbered_checks(SUBTLY_WRONG)
    assert 8 <= len(numbers) <= 12
    assert numbers == list(range(1, len(numbers) + 1))


def test_subtly_wrong_rule_carries_the_assumption_mark_until_the_owner_edits_it() -> None:
    assert "[Assumption]" in SUBTLY_WRONG.read_text()


def test_subtly_wrong_rule_declares_exactly_the_two_globs() -> None:
    assert tuple(_rule_globs(SUBTLY_WRONG)) == SUBTLY_WRONG_GLOBS


@pytest.mark.parametrize(
    "path",
    [
        "referral-check/src/refcheck/fhir/bundle.py",
        "ticket-radar/src/radar/fhir/mapper.py",
        "shared/src/caseshared/gateway/config.py",
    ],
)
def test_subtly_wrong_rule_loads_for_a_path_inside_the_globs(path: str) -> None:
    assert rule_loads(SUBTLY_WRONG, path)


@pytest.mark.parametrize(
    "path",
    [
        "referral-check/src/refcheck/merge/merge.py",
        "shared/src/caseshared/audit/audit.py",
        "referral-check/docs/fhir/notes.md",
        "shared/gateway/config.py",
    ],
)
def test_subtly_wrong_rule_does_not_load_for_a_path_outside_the_globs(path: str) -> None:
    assert not rule_loads(SUBTLY_WRONG, path)


def test_reviewer_cites_the_subtly_wrong_rule_by_number() -> None:
    reviewer = (ROOT / ".claude/agents/reviewer.md").read_text()
    assert ".claude/rules/subtly-wrong.md" in reviewer and "subtly-wrong #N" in reviewer


def test_subtly_wrong_eval_case_expects_the_time_zone_rule_number() -> None:
    assert (SUBTLY_WRONG_EVAL / "case.yaml").is_file()
    zone_number = next(
        int(n)
        for n, line in re.findall(r"^(\d+)\. (.*)$", SUBTLY_WRONG.read_text(), re.MULTILINE)
        if "time zone" in line
    )
    grader = (SUBTLY_WRONG_EVAL / "graders/cites-rule-number.md").read_text()
    assert f"#{zone_number}" in grader
    assert "tzinfo=None" in (SUBTLY_WRONG_EVAL / "change.py").read_text()
