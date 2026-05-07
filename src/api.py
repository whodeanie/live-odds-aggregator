"""FastAPI surface."""
from __future__ import annotations

import datetime as dt
from collections import defaultdict

from fastapi import FastAPI, HTTPException
from sqlalchemy.orm import Session

from src.best_line import ev_uplift_cents
from src.config import Settings
from src.no_vig import no_vig_two_way
from src.store import Snapshot, latest_per_book, make_engine

settings = Settings.from_env()
engine = make_engine(settings.db_path)

app = FastAPI(
    title="Live Odds Aggregator",
    description="Best-line-per-market across sportsbooks. Educational tool.",
)


@app.get("/games")
def list_games() -> list[dict]:
    """Distinct upcoming games in the snapshot table."""
    now = dt.datetime.utcnow()
    cutoff = now + dt.timedelta(days=7)
    with Session(engine) as s:
        rows = (
            s.query(Snapshot)
            .filter(Snapshot.commence_time.between(now, cutoff))
            .all()
        )
    seen: dict[str, dict] = {}
    for r in rows:
        seen.setdefault(
            r.game_id,
            {
                "game_id": r.game_id,
                "home": r.home_team,
                "away": r.away_team,
                "commence_time": r.commence_time.isoformat(),
            },
        )
    return list(seen.values())


@app.get("/best-lines/{game_id}")
def best_lines(game_id: str, market: str = "h2h") -> dict:
    rows = latest_per_book(engine, game_id, market=market)
    if not rows:
        raise HTTPException(status_code=404, detail="no snapshots for game/market")

    by_side: dict[str, list[Snapshot]] = defaultdict(list)
    for r in rows:
        by_side[r.outcome_name].append(r)

    best: dict[str, dict] = {}
    for side, qs in by_side.items():
        winner = max(qs, key=lambda r: r.price_american)
        best[side] = {
            "book": winner.book,
            "price_american": winner.price_american,
            "point": winner.point,
            "ts": winner.ts.isoformat(),
        }
    return {"game_id": game_id, "market": market, "best": best}


@app.get("/ev-uplift/{game_id}")
def ev_uplift(game_id: str, market: str = "h2h") -> dict:
    rows = latest_per_book(engine, game_id, market=market)
    if not rows:
        raise HTTPException(status_code=404, detail="no snapshots")
    by_side: dict[str, list[Snapshot]] = defaultdict(list)
    for r in rows:
        by_side[r.outcome_name].append(r)

    out: dict[str, float] = {}
    for side, qs in by_side.items():
        prices = [q.price_american for q in qs]
        out[side] = round(ev_uplift_cents(max(prices), min(prices)), 2)
    return {"game_id": game_id, "market": market, "ev_uplift_cents": out}


@app.get("/no-vig/{game_id}")
def no_vig(game_id: str) -> dict:
    """Return the no-vig fair probability per book for the moneyline market."""
    rows = latest_per_book(engine, game_id, market="h2h")
    if not rows:
        raise HTTPException(status_code=404, detail="no snapshots")
    by_book: dict[str, dict[str, int]] = defaultdict(dict)
    for r in rows:
        by_book[r.book][r.outcome_name] = r.price_american
    out: dict[str, dict] = {}
    for book, sides in by_book.items():
        if len(sides) != 2:
            continue
        names = list(sides.keys())
        pair = no_vig_two_way(sides[names[0]], sides[names[1]])
        out[book] = {
            names[0]: round(pair.side_a, 4),
            names[1]: round(pair.side_b, 4),
            "vig": round(pair.vig, 4),
        }
    return {"game_id": game_id, "no_vig": out}
