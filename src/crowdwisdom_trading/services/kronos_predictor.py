import logging
from datetime import timedelta

import pandas as pd

from crowdwisdom_trading.models import Bar, Prediction

logger = logging.getLogger(__name__)


class KronosService:
    """Kronos adapter with safe fallback baseline."""

    def __init__(self) -> None:
        self._predictor = None
        self._init_kronos()

    def _init_kronos(self) -> None:
        try:
            from model import Kronos, KronosPredictor, KronosTokenizer  # type: ignore

            tokenizer = KronosTokenizer.from_pretrained("NeoQuasar/Kronos-Tokenizer-base")
            model = Kronos.from_pretrained("NeoQuasar/Kronos-small")
            self._predictor = KronosPredictor(model, tokenizer, max_context=512)
            logger.info("Kronos model loaded.")
        except Exception as exc:
            logger.warning("Kronos unavailable, using baseline predictor: %s", exc)
            self._predictor = None

    def predict_next_move(self, asset: str, bars: list[Bar], horizon_minutes: int = 5) -> Prediction:
        if len(bars) < 20:
            return Prediction(
                asset=asset, horizon_minutes=horizon_minutes, direction="up", confidence=0.51, expected_edge=0.01
            )

        if self._predictor:
            try:
                return self._predict_with_kronos(asset, bars, horizon_minutes)
            except Exception as exc:
                logger.warning("Kronos prediction failed for %s: %s", asset, exc)

        return self._predict_with_baseline(asset, bars, horizon_minutes)

    def _predict_with_kronos(self, asset: str, bars: list[Bar], horizon_minutes: int) -> Prediction:
        df = pd.DataFrame(
            [
                {
                    "open": b.open,
                    "high": b.high,
                    "low": b.low,
                    "close": b.close,
                    "volume": b.volume,
                    "amount": 0.0,
                    "timestamps": b.ts,
                }
                for b in bars[-512:]
            ]
        )
        x_df = df[["open", "high", "low", "close", "volume", "amount"]]
        x_ts = pd.to_datetime(df["timestamps"])
        y_ts = pd.Series([x_ts.iloc[-1] + timedelta(minutes=horizon_minutes)])
        pred_df = self._predictor.predict(
            df=x_df, x_timestamp=x_ts, y_timestamp=y_ts, pred_len=1, T=1.0, top_p=0.9, sample_count=1
        )
        last_close = float(df["close"].iloc[-1])
        next_close = float(pred_df["close"].iloc[0])
        direction = "up" if next_close >= last_close else "down"
        edge = abs(next_close - last_close) / max(last_close, 1e-9)
        confidence = min(0.9, 0.5 + edge * 5)
        return Prediction(
            asset=asset,
            horizon_minutes=horizon_minutes,
            direction=direction,
            confidence=confidence,
            expected_edge=edge,
        )

    def _predict_with_baseline(self, asset: str, bars: list[Bar], horizon_minutes: int) -> Prediction:
        closes = [b.close for b in bars[-20:]]
        short_ret = (closes[-1] - closes[-5]) / max(closes[-5], 1e-9)
        long_ret = (closes[-1] - closes[0]) / max(closes[0], 1e-9)
        score = 0.7 * short_ret + 0.3 * long_ret
        direction = "up" if score >= 0 else "down"
        confidence = max(0.51, min(0.75, 0.5 + abs(score) * 10))
        edge = min(0.05, abs(score))
        return Prediction(
            asset=asset,
            horizon_minutes=horizon_minutes,
            direction=direction,
            confidence=confidence,
            expected_edge=edge,
        )
