"""
Per-market best-line logic.

For a moneyline (h2h), best price for a side is the highest American price
(most positive). For spreads/totals, "best" depends on which side: the bettor
wants the most favorable point at the best price. We treat the line and the
price together: prefer better point first, then better price as tiebreak.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class BookQuote:
    book: str
    price: int
    point: float | None = None


def best_moneyline(quotes: list[BookQuote]) -> BookQuote:
    return max(quotes, key=lambda q: q.price)


def best_spread_for_side(quotes: list[BookQuote], side_is_favorite: bool) -> BookQuote:
    """For a favorite (negative spread), bettor wants the LEAST negative point."""
    if side_is_favorite:
        return max(quotes, key=lambda q: (q.point or 0, q.price))
    return max(quotes, key=lambda q: (-(q.point or 0), q.price))


def ev_uplift_cents(best_price: int, worst_price: int) -> float:
    """
    Cents per dollar gained by always taking the best line over the worst.
    A 3-cent improvement on a 50/50 bet is roughly +1.5% EV.
    """
    from src.no_vig import implied_from_american

    return (implied_from_american(worst_price) - implied_from_american(best_price)) * 100
