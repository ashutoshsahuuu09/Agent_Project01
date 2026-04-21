import logging

from crowdwisdom_trading.agents.data_agent import DataAgent
from crowdwisdom_trading.agents.feedback_agent import FeedbackLoopAgent
from crowdwisdom_trading.agents.prediction_agent import PredictionAgent
from crowdwisdom_trading.agents.risk_agent import RiskAgent
from crowdwisdom_trading.agents.search_agent import SearchAgent

logger = logging.getLogger(__name__)

DEFAULT_ASSETS = {
    "BTC": "BTCUSDT",
    "ETH": "ETHUSDT",
}


class TradingPredictionOrchestrator:
    def __init__(
        self,
        search_agent: SearchAgent,
        data_agent: DataAgent,
        prediction_agent: PredictionAgent,
        risk_agent: RiskAgent,
        feedback_agent: FeedbackLoopAgent,
    ) -> None:
        self.search_agent = search_agent
        self.data_agent = data_agent
        self.prediction_agent = prediction_agent
        self.risk_agent = risk_agent
        self.feedback_agent = feedback_agent

    def run_once(self) -> None:
        for asset, symbol in DEFAULT_ASSETS.items():
            logger.info("=== Asset cycle: %s ===", asset)

            market_signals = self.search_agent.run(asset)
            logger.info("Market signals found: %d", len(market_signals))
            if market_signals:
                top = market_signals[:3]
                for signal in top:
                    logger.info(
                        "[%s] %s | p_yes=%.3f",
                        signal.venue,
                        signal.question[:100],
                        signal.implied_yes_prob,
                    )

            bars = self.data_agent.run(symbol)
            logger.info("Bars fetched for %s: %d", symbol, len(bars))
            if len(bars) < 2:
                logger.warning("Skipping %s due to insufficient bars.", asset)
                continue

            prediction = self.prediction_agent.run(asset, bars)
            multiplier = self.feedback_agent.risk_multiplier(asset)
            plan = self.risk_agent.run(prediction, payout_b=1.0, risk_multiplier=multiplier)

            logger.info(
                "Prediction asset=%s dir=%s conf=%.3f edge=%.4f",
                prediction.asset,
                prediction.direction,
                prediction.confidence,
                prediction.expected_edge,
            )
            logger.info(
                "Position plan asset=%s notional=%.2f fraction=%.4f reason=%s",
                plan.asset,
                plan.suggested_notional,
                plan.kelly_fraction,
                plan.reason,
            )

            # Demo realization logic for assessment scaffolding.
            realized = "up" if bars[-1].close >= bars[-2].close else "down"
            pnl = plan.suggested_notional if prediction.direction == realized else -plan.suggested_notional
            self.feedback_agent.log_result(prediction, realized_direction=realized, pnl=pnl)
            logger.info("Feedback recorded with realized=%s pnl=%.2f", realized, pnl)
