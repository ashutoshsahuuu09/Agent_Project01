import logging
from datetime import datetime, timezone

import requests
from apify_client import ApifyClient

from crowdwisdom_trading.models import Bar

logger = logging.getLogger(__name__)


class BarsService:
    def __init__(self, apify_token: str | None, apify_actor_id: str | None) -> None:
        self.apify_token = apify_token
        self.apify_actor_id = apify_actor_id
        self.apify_client = ApifyClient(apify_token) if apify_token else None

    def fetch_bars(self, symbol: str, interval: str = "5m", limit: int = 1000) -> list[Bar]:
        bars = self._fetch_from_apify(symbol, interval, limit)
        if bars:
            return bars
        return self._fetch_from_binance(symbol, interval, limit)

    def _fetch_from_apify(self, symbol: str, interval: str, limit: int) -> list[Bar]:
        if not self.apify_client or not self.apify_actor_id:
            return []
        try:
            run_input = {"symbol": symbol, "interval": interval, "limit": limit}
            run = self.apify_client.actor(self.apify_actor_id).call(run_input=run_input)
            dataset_id = run.get("defaultDatasetId")
            if not dataset_id:
                return []

            bars: list[Bar] = []
            for item in self.apify_client.dataset(dataset_id).iterate_items():
                bars.append(
                    Bar(
                        ts=datetime.fromisoformat(str(item["ts"]).replace("Z", "+00:00")),
                        open=float(item["open"]),
                        high=float(item["high"]),
                        low=float(item["low"]),
                        close=float(item["close"]),
                        volume=float(item.get("volume", 0.0)),
                    )
                )
            logger.info("Fetched %d bars from Apify for %s", len(bars), symbol)
            return bars
        except Exception as exc:
            logger.warning("Apify bars fetch failed for %s: %s", symbol, exc)
            return []

    def _fetch_from_binance(self, symbol: str, interval: str, limit: int) -> list[Bar]:
        url = "https://api.binance.com/api/v3/klines"
        params = {"symbol": symbol, "interval": interval, "limit": min(limit, 1000)}
        resp = requests.get(url, params=params, timeout=20)
        resp.raise_for_status()
        raw = resp.json()
        bars: list[Bar] = []
        for row in raw:
            bars.append(
                Bar(
                    ts=datetime.fromtimestamp(int(row[0]) / 1000.0, tz=timezone.utc),
                    open=float(row[1]),
                    high=float(row[2]),
                    low=float(row[3]),
                    close=float(row[4]),
                    volume=float(row[5]),
                )
            )
        logger.info("Fetched %d bars from Binance fallback for %s", len(bars), symbol)
        return bars
