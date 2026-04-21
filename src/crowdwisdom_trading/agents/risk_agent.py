from crowdwisdom_trading.models import PositionPlan, Prediction


class RiskAgent:
    def __init__(self, bankroll: float) -> None:
        self.bankroll = bankroll

    def run(self, prediction: Prediction, payout_b: float = 1.0, risk_multiplier: float = 1.0) -> PositionPlan:
        # Kelly for binary outcome: f* = (bp - q) / b
        p = prediction.confidence
        q = 1.0 - p
        b = payout_b
        raw_kelly = max(0.0, (b * p - q) / max(b, 1e-9))
        kelly = min(0.25, raw_kelly * risk_multiplier)  # cap exposure to 25%
        notional = self.bankroll * kelly
        reason = (
            f"kelly={kelly:.4f}, confidence={prediction.confidence:.3f}, "
            f"edge={prediction.expected_edge:.4f}, multiplier={risk_multiplier:.2f}"
        )
        return PositionPlan(
            asset=prediction.asset,
            suggested_notional=notional,
            kelly_fraction=kelly,
            reason=reason,
        )
