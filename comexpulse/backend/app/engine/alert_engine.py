# Alert engine for detecting level breaches and flow alerts
# Section 9.6

from datetime import datetime
from typing import Optional, List
import uuid

from app.models.schemas import AlertEvent, SyntheticTrade
from app.state.store import store
from app.config import settings


class AlertEngine:
    """
    Monitors price movements and trade flow to generate alerts.
    
    Alert types:
    - put_wall_breach: Price crosses below Put Wall
    - call_wall_breach: Price crosses above Call Wall
    - gamma_flip_cross: Price crosses Gamma Flip level
    - flow_alert: Single oversized trade exceeds threshold
    """
    
    def __init__(self, symbol: str):
        self.symbol = symbol
        self.cooldown_seconds = settings.ALERT_COOLDOWN_SECONDS
        self.flow_threshold = settings.FLOW_ALERT_THRESHOLD_USD
        
        # Track previous price relative to levels for breach detection
        self.prev_price = None
        self.prev_call_wall = None
        self.prev_put_wall = None
        self.prev_gamma_flip = None
    
    def check_level_breaches(self, current_price: float, state) -> List[AlertEvent]:
        """
        Check if price has crossed any key gamma levels.
        Implements cooldown to avoid repeat-fire spam.
        """
        alerts = []
        now = datetime.utcnow()
        
        call_wall = state.call_wall
        put_wall = state.put_wall
        gamma_flip = state.gamma_flip
        
        # Check Call Wall breach (price crosses above)
        if (self.prev_price is not None and 
            self.prev_call_wall is not None and
            state.can_fire_alert("call_wall_breach", self.cooldown_seconds)):
            
            crossed_above = (self.prev_price <= call_wall and current_price > call_wall)
            
            if crossed_above:
                alert = AlertEvent(
                    id=f"a_{uuid.uuid4().hex[:4]}",
                    symbol=self.symbol,
                    alertType="call_wall_breach",
                    level=call_wall,
                    price=current_price,
                    ts=now,
                    message="Call Wall Breached"
                )
                alerts.append(alert)
                state.record_alert("call_wall_breach")
        
        # Check Put Wall breach (price crosses below)
        if (self.prev_price is not None and 
            self.prev_put_wall is not None and
            state.can_fire_alert("put_wall_breach", self.cooldown_seconds)):
            
            crossed_below = (self.prev_price >= put_wall and current_price < put_wall)
            
            if crossed_below:
                alert = AlertEvent(
                    id=f"a_{uuid.uuid4().hex[:4]}",
                    symbol=self.symbol,
                    alertType="put_wall_breach",
                    level=put_wall,
                    price=current_price,
                    ts=now,
                    message="Put Wall Breached"
                )
                alerts.append(alert)
                state.record_alert("put_wall_breach")
        
        # Check Gamma Flip cross
        if (self.prev_price is not None and 
            self.prev_gamma_flip is not None and
            state.can_fire_alert("gamma_flip_cross", self.cooldown_seconds)):
            
            crossed_up = (self.prev_price <= gamma_flip and current_price > gamma_flip)
            crossed_down = (self.prev_price >= gamma_flip and current_price < gamma_flip)
            
            if crossed_up or crossed_down:
                direction = "upward" if crossed_up else "downward"
                alert = AlertEvent(
                    id=f"a_{uuid.uuid4().hex[:4]}",
                    symbol=self.symbol,
                    alertType="gamma_flip_cross",
                    level=gamma_flip,
                    price=current_price,
                    ts=now,
                    message=f"Gamma Flip Crossed ({direction})"
                )
                alerts.append(alert)
                state.record_alert("gamma_flip_cross")
        
        # Store current values for next comparison
        self.prev_price = current_price
        self.prev_call_wall = call_wall
        self.prev_put_wall = put_wall
        self.prev_gamma_flip = gamma_flip
        
        return alerts
    
    def check_flow_alert(self, trade: SyntheticTrade, state) -> Optional[AlertEvent]:
        """
        Check if a single trade exceeds the flow alert threshold.
        """
        if abs(trade.estimatedHedgeNotional) >= self.flow_threshold:
            if state.can_fire_alert("flow_alert", 60):  # Shorter cooldown for flow alerts
                alert = AlertEvent(
                    id=f"a_{uuid.uuid4().hex[:4]}",
                    symbol=self.symbol,
                    alertType="flow_alert",
                    level=None,
                    price=trade.strike,
                    ts=trade.timestamp,
                    message=f"Large Flow: {trade.size} {trade.optionType.upper()}s @ {trade.strike}"
                )
                state.record_alert("flow_alert")
                return alert
        return None
    
    def process_alerts(self, alerts: List[AlertEvent]):
        """Add alerts to the global store"""
        for alert in alerts:
            store.add_alert(alert)
