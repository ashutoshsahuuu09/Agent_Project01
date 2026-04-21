from datetime import datetime, timezone

from crowdwisdom_trading.models import FeedbackRecord, Prediction
from crowdwisdom_trading.services.feedback_store import FeedbackStore


class FeedbackLoopAgent:
    def __init__(self, store: FeedbackStore) -> None:
        self.store = store

    def risk_multiplier(self, asset: str) -> float:
        hit_rate = self.store.recent_hit_rate(asset)
        # Scale between 0.5x and 1.5x based on realized hit-rate.
        return max(0.5, min(1.5, 0.5 + 2.0 * (hit_rate - 0.5) + 1.0))

    def log_result(self, prediction: Prediction, realized_direction: str, pnl: float) -> None:
        self.store.add(
            FeedbackRecord(
                asset=prediction.asset,
                predicted_direction=prediction.direction,
                realized_direction=realized_direction,
                confidence=prediction.confidence,
                pnl=pnl,
                ts=datetime.now(timezone.utc),
            )
        )
