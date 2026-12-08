import json
import re
from pathlib import Path

import pytest
from verdict_schema import EXPLAIN_COUNT, check_verdict, load_explain_count

pytestmark = pytest.mark.req("SH-HARNESS")

HERE = Path(__file__).parent
REVIEWER = HERE.parent / "agents" / "reviewer.md"
FIXTURES = HERE / "tests" / "fixtures"


def test_reviewer_schema_declares_exactly_three_explain_items() -> None:
    assert load_explain_count(REVIEWER) == EXPLAIN_COUNT == 3


def test_schema_with_two_explain_items_is_detected(tmp_path: Path) -> None:
    text = REVIEWER.read_text().replace('"explain": ["...", "...", "..."]', '"explain": ["...", "..."]')
    changed = tmp_path / "reviewer.md"
    changed.write_text(text)
    assert load_explain_count(changed) == 2


def test_valid_verdict_passes() -> None:
    assert check_verdict(FIXTURES / "verdict_valid.json", load_explain_count(REVIEWER)) == []


@pytest.mark.parametrize("name", ["verdict_two_items.json", "verdict_no_path_line.json"])
def test_invalid_verdict_fails(name: str) -> None:
    assert check_verdict(FIXTURES / name, load_explain_count(REVIEWER)) != []


def _verdict_errors(tmp_path: Path, item: str) -> list[str]:
    verdict = tmp_path / "verdict.json"
    verdict.write_text(json.dumps({"explain": [item, "a/b.py:1", "a/b.py:2"]}))
    return check_verdict(verdict, EXPLAIN_COUNT)


@pytest.mark.parametrize(
    ("item", "is_valid"),
    [("12:30", False), ("src/app.py:42", True), ("Makefile:7", True)],
    ids=["time-shaped", "path-with-extension", "makefile"],
)
def test_path_line_needs_a_path_part(tmp_path: Path, item: str, is_valid: bool) -> None:
    assert (_verdict_errors(tmp_path, item) == []) is is_valid


def test_reviewer_verdict_schema_has_exactly_three_explain_questions() -> None:
    reviewer = REVIEWER.read_text()
    found = re.search(r'`(\{"decision".*?\})`', reviewer)
    assert found is not None
    schema = found.group(1)
    assert re.search(r'"explain": \["[^"]*", "[^"]*", "[^"]*"\]\}$', schema)
    numbered = re.findall(r"^\d\. .*path:line", reviewer.split("`explain` holds", 1)[1], re.M)
    assert len(numbered) == 3
    assert "Never answer them" in reviewer
