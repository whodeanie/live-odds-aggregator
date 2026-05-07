"""The Odds API client. Returns the raw JSON so the store layer can normalize."""
from __future__ import annotations

import requests

from src.config import Settings

API_BASE = "https://api.the-odds-api.com/v4"


def fetch_odds(settings: Settings) -> list[dict]:
    if not settings.odds_api_key:
        raise RuntimeError("ODDS_API_KEY is not set")
    url = f"{API_BASE}/sports/{settings.sport}/odds"
    params = {
        "apiKey": settings.odds_api_key,
        "regions": settings.region,
        "markets": "h2h,spreads,totals",
        "oddsFormat": "american",
    }
    r = requests.get(url, params=params, timeout=15)
    r.raise_for_status()
    return r.json()
