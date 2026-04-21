import sqlite3
from pathlib import Path

from crowdwisdom_trading.models import FeedbackRecord


class FeedbackStore:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asset TEXT NOT NULL,
                    predicted_direction TEXT NOT NULL,
                    realized_direction TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    pnl REAL NOT NULL,
                    ts TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def add(self, record: FeedbackRecord) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO feedback
                (asset, predicted_direction, realized_direction, confidence, pnl, ts)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    record.asset,
                    record.predicted_direction,
                    record.realized_direction,
                    record.confidence,
                    record.pnl,
                    record.ts.isoformat(),
                ),
            )
            conn.commit()

    def recent_hit_rate(self, asset: str, lookback: int = 50) -> float:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT predicted_direction, realized_direction
                FROM feedback
                WHERE asset = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (asset, lookback),
            ).fetchall()
        if not rows:
            return 0.5
        hits = sum(1 for p, r in rows if p == r)
        return hits / len(rows)
