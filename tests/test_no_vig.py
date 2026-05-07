"""Tests for vig math."""
from __future__ import annotations

import math

from src.no_vig import implied_from_american, implied_from_decimal, no_vig_two_way


def test_american_minus_110_is_about_524() -> None:
    assert math.isclose(implied_from_american(-110), 0.5238095, rel_tol=1e-4)


def test_american_plus_150_is_about_400() -> None:
    assert math.isclose(implied_from_american(150), 0.4000, rel_tol=1e-4)


def test_decimal_2_is_50_percent() -> None:
    assert math.isclose(implied_from_decimal(2.0), 0.5)


def test_no_vig_two_sided_pinches_to_one() -> None:
    pair = no_vig_two_way(-110, -110)
    assert math.isclose(pair.side_a + pair.side_b, 1.0, rel_tol=1e-9)
    assert pair.vig > 0
