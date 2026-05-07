"use client";

import { useEffect, useState } from "react";

type Game = { game_id: string; home: string; away: string; commence_time: string };
type Best = {
  game_id: string;
  market: string;
  best: Record<string, { book: string; price_american: number; point: number | null; ts: string }>;
};

const API = process.env.NEXT_PUBLIC_API ?? "http://localhost:8000";

export default function Home() {
  const [games, setGames] = useState<Game[]>([]);
  const [best, setBest] = useState<Record<string, Best>>({});

  useEffect(() => {
    fetch(`${API}/games`).then((r) => r.json()).then(setGames);
  }, []);

  useEffect(() => {
    games.forEach((g) =>
      fetch(`${API}/best-lines/${g.game_id}?market=h2h`)
        .then((r) => r.json())
        .then((b) => setBest((prev) => ({ ...prev, [g.game_id]: b })))
    );
  }, [games]);

  return (
    <main style={{ fontFamily: "system-ui, sans-serif", maxWidth: 880, margin: "40px auto", padding: "0 20px" }}>
      <h1 style={{ fontFamily: "Crimson Pro, Georgia, serif", fontSize: 36, margin: 0 }}>Live odds aggregator</h1>
      <p style={{ color: "#888" }}>Best moneyline price across books. Educational tool.</p>
      {games.length === 0 && <p>No games loaded yet.</p>}
      <div style={{ display: "grid", gap: 12, marginTop: 20 }}>
        {games.map((g) => (
          <div key={g.game_id} style={{ border: "1px solid #1f1f1f", borderRadius: 8, padding: 12 }}>
            <div style={{ fontWeight: 600 }}>
              {g.away} at {g.home}
            </div>
            <div style={{ color: "#888", fontSize: 12 }}>{new Date(g.commence_time).toLocaleString()}</div>
            {best[g.game_id] && (
              <div style={{ display: "flex", gap: 16, marginTop: 8, flexWrap: "wrap" }}>
                {Object.entries(best[g.game_id].best).map(([side, q]) => (
                  <div key={side} style={{ background: "#0d0d0d", border: "1px solid #1f1f1f", padding: "8px 12px", borderRadius: 6 }}>
                    <div style={{ fontSize: 12, color: "#888" }}>
                      {side} via {q.book}
                    </div>
                    <div style={{ color: "#d4a574", fontSize: 18 }}>
                      {q.price_american > 0 ? `+${q.price_american}` : q.price_american}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </main>
  );
}
