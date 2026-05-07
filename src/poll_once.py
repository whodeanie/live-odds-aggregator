"""One-shot poll for smoke testing."""
from __future__ import annotations

import logging

from src.config import Settings
from src.odds_client import fetch_odds
from src.store import insert, make_engine

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("poll_once")


def main() -> None:
    s = Settings.from_env()
    engine = make_engine(s.db_path)
    payload = fetch_odds(s)
    n = insert(engine, payload)
    log.info("inserted %s rows", n)


if __name__ == "__main__":
    main()
