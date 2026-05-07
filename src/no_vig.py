"""
Vig removal helpers.

Implied probability of an American price:
    if price > 0: 100 / (price + 100)
    if price < 0: -price / (-price + 100)
A two-way market with implied probabilities (p1, p2) typically sums to 1 + vig.
The no-vig fair probability is each component renormalized:
    fair_i = p_i / (p_1 + p_2)
"""
from __future__ import annotations

from dataclasses import dataclass


def implied_from_american(price: int) -> float:
    if price == 0:
        raise ValueError("price cannot be zero")
    if price > 0:
        return 100.0 / (price + 100)
    return -price / (-price + 100)


def implied_from_decimal(decimal: float) -> float:
    if decimal <= 1:
        raise ValueError("decimal odds must exceed 1")
    return 1.0 / decimal


@dataclass
class NoVigPair:
    side_a: float
    side_b: float
    vig: float


def no_vig_two_way(price_a: int, price_b: int) -> NoVigPair:
    """Return no-vig fair probabilities for both sides plus the vig fraction."""
    pa = implied_from_american(price_a)
    pb = implied_from_american(price_b)
    total = pa + pb
    return NoVigPair(side_a=pa / total, side_b=pb / total, vig=total - 1.0)
