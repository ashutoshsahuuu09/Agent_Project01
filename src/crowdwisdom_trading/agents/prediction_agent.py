from crowdwisdom_trading.models import Bar, Prediction
from crowdwisdom_trading.services.kronos_predictor import KronosService


class PredictionAgent:
    def __init__(self, kronos_service: KronosService) -> None:
        self.kronos_service = kronos_service

    def run(self, asset: str, bars: list[Bar]) -> Prediction:
        return self.kronos_service.predict_next_move(asset=asset, bars=bars, horizon_minutes=5)
