# ComexPulse Data Models (Pydantic schemas)

from pydantic import BaseModel, Field
from typing import Literal, Optional, Tuple
from datetime import datetime


class Instrument(BaseModel):
    """Instrument metadata (FR-5 instrument universe)"""
    symbol: str
    name: str
    exchange: str
    assetClass: Literal["future", "etf"]
    contractMultiplier: float
    tickSize: float
    tickValue: float


class Quote(BaseModel):
    """Real-time quote for an instrument"""
    symbol: str
    last: float
    change: float
    changePct: float
    sessionOpen: float
    sessionHigh: float
    sessionLow: float
    ts: datetime


class MiroPoint(BaseModel):
    """Single MIRO data point at a timestamp"""
    ts: datetime
    total: float
    calls: float
    puts: float
    nextExpiry: float
    retail: float


class MiroSignal(BaseModel):
    """MIRO signal gauge data for watchlist (FR-3.3)"""
    range30d: Tuple[float, float]
    range5d: Tuple[float, float]
    current: float


class WatchlistItem(BaseModel):
    """Watchlist row data (FR-3)"""
    symbol: str
    name: str
    last: float
    change: float
    changePct: float
    miroValue: float
    miroSignal: MiroSignal
    callWall: float
    putWall: float


class KeyLevels(BaseModel):
    """Key structural levels panel (FR-6)"""
    symbol: str
    expiry: Literal["front", "all"]
    callWall: float
    putWall: float
    gammaFlip: float
    hedgeWall: float
    keyGammaStrike: float
    miroRange30d: Tuple[float, float]
    asOf: datetime


class GexBar(BaseModel):
    """Gamma exposure by strike (FR-8)"""
    strike: float
    callGamma: float
    putGamma: float
    netGamma: float


class AlertEvent(BaseModel):
    """Alert event (FR-7)"""
    id: str
    symbol: str
    alertType: Literal["put_wall_breach", "call_wall_breach", "gamma_flip_cross", "flow_alert"]
    level: Optional[float] = None
    price: Optional[float] = None
    ts: datetime
    message: str


class SyntheticTrade(BaseModel):
    """Synthetic options trade from flow generator"""
    timestamp: datetime
    strike: float
    optionType: Literal["call", "put"]
    side: Literal["buy", "sell"]
    size: int
    impliedDelta: float
    isNextExpiry: bool
    isRetail: bool
    estimatedHedgeNotional: float


class MiroSeriesData(BaseModel):
    """Full MIRO time series response"""
    symbol: str
    model: Literal["legacy", "current"]
    view: Literal["total", "putcall"]
    points: list[MiroPoint]


class WebSocketSnapshot(BaseModel):
    """WebSocket snapshot message on connect"""
    type: Literal["snapshot"] = "snapshot"
    quote: Quote
    miroSeries: dict[str, MiroSeriesData]
    levels: KeyLevels


class WebSocketQuoteTick(BaseModel):
    """WebSocket live quote update"""
    type: Literal["quote"] = "quote"
    symbol: str
    last: float
    change: float
    changePct: float
    ts: datetime


class WebSocketMiroPoint(BaseModel):
    """WebSocket MIRO point update"""
    type: Literal["miro_point"] = "miro_point"
    symbol: str
    model: Literal["legacy", "current"]
    ts: datetime
    total: float
    calls: float
    puts: float
    nextExpiry: float
    retail: float


class WebSocketLevelsUpdate(BaseModel):
    """WebSocket levels recompute update"""
    type: Literal["levels_update"] = "levels_update"
    symbol: str
    callWall: float
    putWall: float
    gammaFlip: float
    hedgeWall: float
    keyGammaStrike: float
    asOf: datetime


class WebSocketAlert(BaseModel):
    """WebSocket alert push"""
    type: Literal["alert"] = "alert"
    id: str
    symbol: str
    alertType: Literal["put_wall_breach", "call_wall_breach", "gamma_flip_cross", "flow_alert"]
    level: Optional[float]
    price: Optional[float]
    ts: datetime
    message: str
