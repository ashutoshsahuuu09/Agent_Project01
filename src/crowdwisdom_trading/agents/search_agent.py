from crowdwisdom_trading.models import MarketSignal
from crowdwisdom_trading.services.market_data import MarketDiscoveryService


class SearchAgent:
    def __init__(self, market_service: MarketDiscoveryService) -> None:
        self.market_service = market_service

    def run(self, asset: str) -> list[MarketSignal]:
        return self.market_service.discover_polymarket(asset) + self.market_service.discover_kalshi(asset)
