# Synthetic options trade flow generator
# Section 9.4

import numpy as np
from datetime import datetime
from typing import Optional, List

from app.models.schemas import SyntheticTrade
from app.state.store import store
from app.engine.instruments import INSTRUMENTS


class FlowGenerator:
    """
    Generates synthetic options trades using a Poisson process.
    Trade arrival rate varies by time-of-day to simulate realistic activity patterns.
    """
    
    def __init__(self, symbol: str, seed: Optional[int] = None):
        self.symbol = symbol
        self.rng = np.random.default_rng(seed)
        
        # Get instrument details
        inst = INSTRUMENTS.get(symbol)
        self.contract_multiplier = inst.contractMultiplier if inst else 100
        
        # Retail size thresholds (from config)
        if "MGC" in symbol or "SIL" in symbol:
            self.retail_threshold = 25  # Micros
        else:
            self.retail_threshold = 10  # Standard contracts
        
        # Base trade arrival rate (trades per minute)
        self.base_rate = 2.0
    
    def get_time_adjusted_rate(self, current_hour_utc: int) -> float:
        """
        Adjust trade arrival rate based on time of day.
        Higher during London/NY overlap (8am-11am ET = 12pm-3pm UTC).
        Lower overnight.
        """
        # Convert UTC to ET (rough approximation)
        et_hour = (current_hour_utc - 4) % 24
        
        # Peak hours: 8am-11am ET (London/NY overlap)
        if 8 <= et_hour <= 11:
            return 3.0  # High activity
        # Secondary peak: 10pm-2am ET (Asia/London overlap)
        elif 22 <= et_hour or et_hour <= 2:
            return 1.5  # Medium activity
        # Overnight lull: 2am-6am ET
        elif 2 <= et_hour <= 6:
            return 0.5  # Low activity
        else:
            return 1.5  # Normal
    
    def generate_trade(
        self,
        current_price: float,
        strikes: List[float],
        is_next_expiry: bool = False
    ) -> Optional[SyntheticTrade]:
        """
        Generate a single synthetic options trade.
        
        Args:
            current_price: Current underlying price
            strikes: Available strikes
            is_next_expiry: Whether this trade is in next expiry
        
        Returns:
            SyntheticTrade object or None if no trade generated
        """
        if not strikes:
            return None
        
        now = datetime.utcnow()
        
        # Select strike (prefer near ATM and round numbers)
        atm_strike = min(strikes, key=lambda s: abs(s - current_price))
        
        # Weighted random selection favoring ATM
        distances = [abs(s - atm_strike) for s in strikes]
        weights = np.exp(-np.array(distances) / (len(strikes) * 0.3))
        strike_idx = self.rng.choice(len(strikes), p=weights / weights.sum())
        selected_strike = strikes[strike_idx]
        
        # Option type: slightly more calls than puts (typical bias)
        option_type = "call" if self.rng.random() < 0.55 else "put"
        
        # Side: roughly equal buy/sell
        side = "buy" if self.rng.random() < 0.5 else "sell"
        
        # Size: lognormal distribution (mostly small, occasional large)
        size = max(1, int(self.rng.lognormal(1.5, 1.0)))
        
        # Determine if retail (based on size threshold)
        is_retail = size <= self.retail_threshold
        
        # Calculate delta (simplified Black-76 delta approximation)
        moneyness = (selected_strike - current_price) / current_price
        if option_type == "call":
            delta = 0.5 - moneyness * 2  # Rough approximation
        else:
            delta = -0.5 - moneyness * 2
        delta = max(-1, min(1, delta))  # Clamp to [-1, 1]
        
        # Estimated hedge notional
        # Formula: -delta × size × contractMultiplier × sign(dealerPosition)
        # Dealer position sign: +1 if customer buys, -1 if customer sells
        dealer_sign = -1 if side == "buy" else 1
        hedge_notional = -delta * size * self.contract_multiplier * dealer_sign * current_price
        
        return SyntheticTrade(
            timestamp=now,
            strike=selected_strike,
            optionType=option_type,
            side=side,
            size=size,
            impliedDelta=round(delta, 3),
            isNextExpiry=is_next_expiry,
            isRetail=is_retail,
            estimatedHedgeNotional=round(hedge_notional, 2)
        )
    
    def should_generate_trade(self, dt_seconds: float) -> bool:
        """
        Determine if a trade should be generated in this time step.
        Uses Poisson process with time-adjusted rate.
        """
        hour = datetime.utcnow().hour
        adjusted_rate = self.get_time_adjusted_rate(hour)
        
        # Expected number of trades in this interval
        expected_trades = adjusted_rate * (dt_seconds / 60.0)
        
        # Poisson draw
        num_trades = self.rng.poisson(expected_trades)
        
        return num_trades > 0
