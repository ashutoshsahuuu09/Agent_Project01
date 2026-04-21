from crowdwisdom_trading.agents.data_agent import DataAgent
from crowdwisdom_trading.agents.feedback_agent import FeedbackLoopAgent
from crowdwisdom_trading.agents.prediction_agent import PredictionAgent
from crowdwisdom_trading.agents.risk_agent import RiskAgent
from crowdwisdom_trading.agents.search_agent import SearchAgent
from crowdwisdom_trading.config import settings
from crowdwisdom_trading.logging_config import setup_logging
from crowdwisdom_trading.orchestrator import TradingPredictionOrchestrator
from crowdwisdom_trading.services.bars_data import BarsService
from crowdwisdom_trading.services.feedback_store import FeedbackStore
from crowdwisdom_trading.services.kronos_predictor import KronosService
from crowdwisdom_trading.services.market_data import MarketDiscoveryService


def main() -> None:
    setup_logging(settings.log_level)

    market_service = MarketDiscoveryService()
    bars_service = BarsService(settings.apify_token, settings.apify_ohlcv_actor_id)
    kronos_service = KronosService()
    feedback_store = FeedbackStore(settings.database_path)

    search_agent = SearchAgent(market_service)
    data_agent = DataAgent(bars_service)
    prediction_agent = PredictionAgent(kronos_service)
    risk_agent = RiskAgent(bankroll=settings.risk_free_bet_size)
    feedback_agent = FeedbackLoopAgent(feedback_store)

    orchestrator = TradingPredictionOrchestrator(
        search_agent=search_agent,
        data_agent=data_agent,
        prediction_agent=prediction_agent,
        risk_agent=risk_agent,
        feedback_agent=feedback_agent,
    )
    orchestrator.run_once()


if __name__ == "__main__":
    main()
