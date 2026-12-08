"""`Count` refuses impossible counts where a scorer makes them, and `f1` expresses F1 as a Count."""

from __future__ import annotations

import pytest

from caseshared.evals.metrics import wilson
from caseshared.evals.runner import Count, f1

pytestmark = pytest.mark.req("SH-EVAL")


@pytest.mark.parametrize(("hits", "total"), [(5, 3), (-1, 3), (1, -1)])
def test_count_out_of_range_fails_at_creation_naming_the_metric(hits: int, total: int) -> None:
    with pytest.raises(ValueError, match=r"need 0 <= hits <= total") as raised:
        Count(hits, total, metric="recall")
    assert raised.value.fields == {"label": "metric 'recall'", "hits": hits, "total": total}  # type: ignore[attr-defined]


def test_count_without_a_name_still_says_what_is_wrong() -> None:
    with pytest.raises(ValueError, match=r"need 0 <= hits <= total") as raised:
        Count(4, 2)
    assert raised.value.fields["label"] == "a Count"  # type: ignore[attr-defined]


def test_count_refuses_non_integers() -> None:
    with pytest.raises(TypeError, match="must be int"):
        Count(0.5, 1)  # type: ignore[arg-type]
    with pytest.raises(TypeError, match="must be int"):
        Count(True, 1)


def test_count_edges_are_valid_and_the_name_does_not_change_equality() -> None:
    assert Count(0, 0) == Count(0, 0, metric="x")
    assert Count(3, 3).hits == 3


def test_f1_is_two_tp_of_two_tp_plus_fp_plus_fn() -> None:
    c = f1(tp=8, fp=2, fn=2)
    assert (c.hits, c.total, c.metric) == (16, 20, "f1")
    assert c.hits / c.total == pytest.approx(0.8)
    low, high = wilson(c.hits, c.total)
    assert low < 0.8 < high


def test_f1_with_nothing_found_or_expected_is_zero_of_zero() -> None:
    assert f1(0, 0, 0) == Count(0, 0)


def test_f1_refuses_negative_counts() -> None:
    with pytest.raises(ValueError, match="metric f1") as raised:
        f1(1, -1, 0)
    assert raised.value.fields == {"tp": 1, "fp": -1, "fn": 0}  # type: ignore[attr-defined]
