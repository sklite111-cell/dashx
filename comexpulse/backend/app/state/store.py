# In-memory state store for simulation data

from typing import Dict, List, Optional, Set
from datetime import datetime, timedelta
import numpy as np

from app.models.schemas import (
    Quote, MiroPoint, KeyLevels, AlertEvent, SyntheticTrade, GexBar
)


class InstrumentState:
    """Holds all simulation state for a single instrument"""
    
    def __init__(self, symbol: str, seed: Optional[int] = None):
        self.symbol = symbol
        self.rng = np.random.default_rng(seed)
        
        # Price state
        self.price: float = 0.0
        self.anchor: float = 0.0
        self.session_open: float = 0.0
        self.session_high: float = 0.0
        self.session_low: float = 0.0
        self.last_update: datetime = datetime.utcnow()
        
        # Options chain state
        self.strikes: List[float] = []
        self.call_oi: Dict[float, float] = {}
        self.put_oi: Dict[float, float] = {}
        self.expirations: List[str] = ["front", "next", "quarterly"]
        
        # Gamma levels
        self.call_wall: float = 0.0
        self.put_wall: float = 0.0
        self.gamma_flip: float = 0.0
        self.hedge_wall: float = 0.0
        self.key_gamma_strike: float = 0.0
        
        # MIRO series - both models
        self.miro_legacy_points: List[MiroPoint] = []
        self.miro_current_points: List[MiroPoint] = []
        self.miro_trades: List[SyntheticTrade] = []  # Raw trade log for rolling window
        
        # 30-day range tracking (simulated historical extremes)
        self.miro_30d_max: float = 500000
        self.miro_30d_min: float = -500000
        
        # Alerts
        self.last_alert_time: Dict[str, datetime] = {}
        
        # WebSocket subscribers
        self.subscribers: Set = set()
    
    def get_quote(self) -> Quote:
        change = self.price - self.session_open
        change_pct = (change / self.session_open * 100) if self.session_open != 0 else 0
        return Quote(
            symbol=self.symbol,
            last=self.price,
            change=change,
            changePct=round(change_pct, 2),
            sessionOpen=self.session_open,
            sessionHigh=self.session_high,
            sessionLow=self.session_low,
            ts=datetime.utcnow()
        )
    
    def get_levels(self, expiry: str = "front") -> KeyLevels:
        return KeyLevels(
            symbol=self.symbol,
            expiry=expiry,  # For v1, same levels regardless of expiry selection
            callWall=round(self.call_wall, 2),
            putWall=round(self.put_wall, 2),
            gammaFlip=round(self.gamma_flip, 2),
            hedgeWall=round(self.hedge_wall, 2),
            keyGammaStrike=round(self.key_gamma_strike, 2),
            miroRange30d=(round(self.miro_30d_min, 0), round(self.miro_30d_max, 0)),
            asOf=datetime.utcnow()
        )
    
    def get_gex_bars(self, expiry: str = "front") -> List[GexBar]:
        """Return gamma exposure by strike"""
        bars = []
        for strike in sorted(self.strikes):
            call_g = self.call_oi.get(strike, 0)
            put_g = self.put_oi.get(strike, 0)
            net_g = call_g - put_g
            bars.append(GexBar(
                strike=strike,
                callGamma=call_g,
                putGamma=put_g,
                netGamma=net_g
            ))
        return bars
    
    def can_fire_alert(self, alert_type: str, cooldown_seconds: int) -> bool:
        """Check if enough time has passed since last alert of this type"""
        last_time = self.last_alert_time.get(alert_type)
        if last_time is None:
            return True
        return (datetime.utcnow() - last_time).total_seconds() > cooldown_seconds
    
    def record_alert(self, alert_type: str):
        """Record when an alert was fired"""
        self.last_alert_time[alert_type] = datetime.utcnow()


class Store:
    """Global in-memory store for all instrument states"""
    
    _instance: Optional['Store'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.states: Dict[str, InstrumentState] = {}
            cls._instance.watchlist: List[str] = ["GC", "SI", "MGC", "SIL", "GLD", "SLV", "IAU"]
            cls._instance.alerts: List[AlertEvent] = []
            cls._instance.max_alerts = 200
        return cls._instance
    
    def get_state(self, symbol: str) -> Optional[InstrumentState]:
        return self.states.get(symbol)
    
    def create_state(self, symbol: str, seed: Optional[int] = None) -> InstrumentState:
        state = InstrumentState(symbol, seed)
        self.states[symbol] = state
        return state
    
    def get_or_create_state(self, symbol: str, seed: Optional[int] = None) -> InstrumentState:
        if symbol not in self.states:
            return self.create_state(symbol, seed)
        return self.states[symbol]
    
    def add_alert(self, alert: AlertEvent):
        self.alerts.append(alert)
        # Trim old alerts
        if len(self.alerts) > self.max_alerts:
            self.alerts = self.alerts[-self.max_alerts:]
    
    def get_alerts(self, symbol: Optional[str] = None, since: Optional[datetime] = None) -> List[AlertEvent]:
        filtered = self.alerts
        if symbol:
            filtered = [a for a in filtered if a.symbol == symbol]
        if since:
            filtered = [a for a in filtered if a.ts > since]
        return filtered
    
    def is_in_watchlist(self, symbol: str) -> bool:
        return symbol in self.watchlist
    
    def add_to_watchlist(self, symbol: str):
        if symbol not in self.watchlist:
            self.watchlist.append(symbol)
    
    def remove_from_watchlist(self, symbol: str):
        # Don't remove the core instruments
        core = ["GC", "SI", "MGC", "SIL", "GLD", "SLV", "IAU"]
        if symbol not in core and symbol in self.watchlist:
            self.watchlist.remove(symbol)


# Singleton instance
store = Store()
