import logging
from datetime import datetime, timezone

import requests

from crowdwisdom_trading.models import MarketSignal

logger = logging.getLogger(__name__)


class MarketDiscoveryService:
    def __init__(self, timeout: int = 15) -> None:
        self.timeout = timeout

    def discover_polymarket(self, asset: str) -> list[MarketSignal]:
        url = "https://gamma-api.polymarket.com/markets"
        params = {"limit": 50, "active": True}
        signals: list[MarketSignal] = []
        try:
            resp = requests.get(url, params=params, timeout=self.timeout)
            resp.raise_for_status()
            data = resp.json()
            for m in data:
                question = str(m.get("question", ""))
                if asset.lower() not in question.lower():
                    continue
                yes_price = m.get("outcomePrices", [0.5])[0]
                try:
                    yes_prob = float(yes_price)
                except (TypeError, ValueError):
                    yes_prob = 0.5
                expiry = None
                if m.get("endDate"):
                    try:
                        expiry = datetime.fromisoformat(
                            str(m["endDate"]).replace("Z", "+00:00")
                        )
                    except ValueError:
                        expiry = None
                signals.append(
                    MarketSignal(
                        venue="polymarket",
                        market_id=str(m.get("id", "")),
                        question=question,
                        implied_yes_prob=max(0.0, min(1.0, yes_prob)),
                        expiry=expiry,
                    )
                )
        except Exception as exc:
            logger.warning("Polymarket discovery failed for %s: %s", asset, exc)
        return signals

    def discover_kalshi(self, asset: str) -> list[MarketSignal]:
        # Public endpoint may change; keep graceful failure behavior.
        url = "https://api.elections.kalshi.com/trade-api/v2/markets"
        signals: list[MarketSignal] = []
        try:
            resp = requests.get(url, timeout=self.timeout)
            resp.raise_for_status()
            data = resp.json().get("markets", [])
            for m in data:
                title = str(m.get("title", ""))
                if asset.lower() not in title.lower():
                    continue
                yes_ask = float(m.get("yes_ask", 50.0)) / 100.0
                close_ts = m.get("close_time")
                expiry = (
                    datetime.fromtimestamp(int(close_ts), tz=timezone.utc)
                    if close_ts
                    else None
                )
                signals.append(
                    MarketSignal(
                        venue="kalshi",
                        market_id=str(m.get("ticker", "")),
                        question=title,
                        implied_yes_prob=max(0.0, min(1.0, yes_ask)),
                        expiry=expiry,
                    )
                )
        except Exception as exc:
            logger.warning("Kalshi discovery failed for %s: %s", asset, exc)
        return signals
