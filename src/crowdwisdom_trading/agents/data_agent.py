from crowdwisdom_trading.models import Bar
from crowdwisdom_trading.services.bars_data import BarsService


class DataAgent:
    def __init__(self, bars_service: BarsService) -> None:
        self.bars_service = bars_service

    def run(self, symbol: str) -> list[Bar]:
        return self.bars_service.fetch_bars(symbol=symbol, interval="5m", limit=1000)
