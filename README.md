# live-odds-aggregator

Pulls live odds from multiple sportsbooks via The Odds API and surfaces the best
available price per market. Computes the implied "no vig" probability and the
expected value gain a user captures by always betting the best price ("line
shopping"), versus betting a single book.

> Educational analytics tool. Not financial advice.

## Why I built this

Line shopping is the closest thing to free expected value in a sportsbook market.
The math is simple, the data work is moderate (multiple books, freshness, market
joins), and the output is a clean dashboard. It demonstrates an end-to-end
pipeline that anyone hiring an Applied AI engineer cares about: flaky external
APIs, structured normalization, freshness-aware UI, deployment.

## What it does

1. Polls The Odds API for the chosen sport (default NFL) at configurable
   intervals.
2. Stores snapshots in SQLite, same append-only schema as the line movement
   tracker.
3. For each (game, market, side), computes the best price across books.
4. Computes implied probability per book and the no-vig fair probability for
   the consensus line.
5. Surfaces the EV uplift from line shopping: the difference, in cents per
   dollar, between always taking the best line and always taking the worst.

## Cost note

Free tier of The Odds API is 500 requests per month. One sport, polled every
30 minutes, fits comfortably. Multiple sports or short polling intervals
require a paid tier; surface this clearly upfront.

## Technical interesting bits

* **No-vig fair probability.** A book quoting -110 / -110 implies 52.4% on each
  side, summing to 104.8%. The 4.8% is the vig. Renormalising both implied
  probabilities to sum to 1 yields the no-vig fair line. Useful as a sanity
  benchmark for whether your edge estimate makes sense.
* **Best line per side.** For a moneyline, "best" is the highest decimal odds
  on each side. For a spread, best is the most favorable point at the most
  favorable price. The aggregator handles both.
* **Freshness chip.** The dashboard renders a chip showing how stale each book's
  data is in seconds. Without this, line shopping is a lie.
* **Single SQLite file, no Postgres needed.** Deployable to a Mac mini.

## Run it locally

```bash
pip install -r requirements.txt
cp .env.example .env  # paste your Odds API key
python -m src.poll_once
python -m src.api      # FastAPI on :8000
cd web && npm i && npm run dev   # Next.js dashboard on :3000
```

## API endpoints

```
GET /games?sport=americanfootball_nfl
GET /best-lines/{game_id}
GET /ev-uplift/{game_id}
```

## Project layout

```
src/
  config.py
  odds_client.py
  store.py            # snapshots table
  best_line.py        # per-market best price logic
  no_vig.py           # vig removal
  api.py              # FastAPI surface
web/
  app/                # Next.js 14 app router
  components/         # board grid, freshness chips
tests/
```

## Disclaimer

Educational. Always verify the live price at the sportsbook before placing any
bet. Stale aggregator data is the canonical way to lose to a closing line.
