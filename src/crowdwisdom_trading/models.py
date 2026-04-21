from datetime import datetime
from pydantic import BaseModel


class MarketSignal(BaseModel):
    venue: str
    market_id: str
    question: str
    implied_yes_prob: float
    expiry: datetime | None = None


class Bar(BaseModel):
    ts: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0


class Prediction(BaseModel):
    asset: str
    horizon_minutes: int
    direction: str  # "up" or "down"
    confidence: float
    expected_edge: float


class PositionPlan(BaseModel):
    asset: str
    suggested_notional: float
    kelly_fraction: float
    reason: str


class FeedbackRecord(BaseModel):
    asset: str
    predicted_direction: str
    realized_direction: str
    confidence: float
    pnl: float
    ts: datetime
