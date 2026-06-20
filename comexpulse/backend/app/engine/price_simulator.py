# Price simulation using mean-reverting random walk (Ornstein-Uhlenbeck process)
# Section 9.2

import numpy as np
from datetime import datetime
from typing import Optional

from app.engine.instruments import SEED_PRICES, VOLATILITIES, STRIKE_SPACING
from app.state.store import store


class PriceSimulator:
    """
    Simulates price movement using a mean-reverting random walk.
    
    Formula: price[t+1] = price[t] + theta * (anchor - price[t]) * dt + sigma * sqrt(dt) * Z
    where Z ~ N(0,1), theta is mean reversion speed, sigma is volatility
    """
    
    def __init__(self, symbol: str, seed: Optional[int] = None):
        self.symbol = symbol
        self.rng = np.random.default_rng(seed)
        
        # Initialize price from seed
        self.price = SEED_PRICES.get(symbol, 100.0)
        self.anchor = self.price
        
        # Get instrument parameters
        self.volatility = VOLATILITIES.get(symbol, 0.15)
        self.tick_size = STRIKE_SPACING.get(symbol, 1.0) / 10  # Tick is smaller than strike spacing
        
        # Mean reversion parameters
        self.theta = 0.001  # Speed of mean reversion (small for realistic wandering)
        self.anchor_drift = 0.0005  # How much the anchor itself drifts
        
        # Session tracking
        self.session_open = self.price
        self.session_high = self.price
        self.session_low = self.price
    
    def tick(self, dt_seconds: float = 1.0) -> float:
        """
        Advance price by one tick.
        
        Args:
            dt_seconds: Time step in seconds (used to scale volatility)
        
        Returns:
            New price snapped to tick size
        """
        dt = dt_seconds / (24 * 3600)  # Convert to days
        
        # Drift the anchor slowly
        anchor_change = self.rng.normal(0, self.anchor_drift * self.price * np.sqrt(dt))
        self.anchor += anchor_change
        
        # Keep anchor within reasonable bounds (±10% from start)
        initial_price = SEED_PRICES.get(self.symbol, 100.0)
        self.anchor = np.clip(self.anchor, initial_price * 0.9, initial_price * 1.1)
        
        # Ornstein-Uhlenbeck step
        mean_reversion = self.theta * (self.anchor - self.price) * dt
        diffusion = self.volatility * self.price * np.sqrt(dt) * self.rng.normal()
        
        new_price = self.price + mean_reversion + diffusion
        
        # Snap to tick size
        new_price = round(new_price / self.tick_size) * self.tick_size
        
        # Update session stats
        self.price = new_price
        self.session_high = max(self.session_high, new_price)
        self.session_low = min(self.session_low, new_price)
        
        return new_price
    
    def initialize_state(self):
        """Initialize or update the store state with current price data"""
        state = store.get_or_create_state(self.symbol)
        state.price = self.price
        state.anchor = self.anchor
        state.session_open = self.session_open
        state.session_high = self.session_high
        state.session_low = self.session_low
        state.last_update = datetime.utcnow()
    
    def reset_session(self):
        """Start a new trading session"""
        self.session_open = self.price
        self.session_high = self.price
        self.session_low = self.price
