# MIRO (Metals Impact of Real-time Options) aggregation
# Section 9.5

from datetime import datetime, timedelta
from typing import List, Dict, Optional

from app.models.schemas import MiroPoint, SyntheticTrade
from app.state.store import store


class MiroAggregator:
    """
    Computes MIRO series under both Legacy and Current models.
    
    - Legacy model: Pure cumulative sum from session open (never resets)
    - Current model: Rolling window sum that decays older contributions
    """
    
    def __init__(self, symbol: str):
        self.symbol = symbol
        self.window_minutes = 30  # Default rolling window for Current model
    
    def compute_trade_contribution(self, trade: SyntheticTrade) -> float:
        """
        Compute the MIRO contribution from a single trade.
        This is the estimated hedge notional that dealers must trade.
        """
        return trade.estimatedHedgeNotional
    
    def add_trade(self, trade: SyntheticTrade, state):
        """
        Add a trade to the running tally and update MIRO points.
        """
        state.miro_trades.append(trade)
        
        # Trim old trades (keep last 2 hours for rolling window calculations)
        cutoff = datetime.utcnow() - timedelta(hours=2)
        state.miro_trades = [t for t in state.miro_trades if t.timestamp > cutoff]
    
    def compute_legacy_miro(self, trades: List[SyntheticTrade]) -> Dict[str, float]:
        """
        Compute Legacy model MIRO: cumulative sum from session start.
        Returns totals for: total, calls, puts, nextExpiry, retail
        """
        total = 0.0
        calls = 0.0
        puts = 0.0
        next_expiry = 0.0
        retail = 0.0
        
        for trade in trades:
            contrib = self.compute_trade_contribution(trade)
            total += contrib
            
            if trade.optionType == "call":
                calls += contrib
            else:
                puts += contrib
            
            if trade.isNextExpiry:
                next_expiry += contrib
            
            if trade.isRetail:
                retail += contrib
        
        return {
            "total": total,
            "calls": calls,
            "puts": puts,
            "nextExpiry": next_expiry,
            "retail": retail
        }
    
    def compute_current_miro(
        self,
        trades: List[SyntheticTrade],
        window_minutes: int = 30
    ) -> Dict[str, float]:
        """
        Compute Current model MIRO: rolling window sum.
        Only includes trades within the specified time window.
        """
        cutoff = datetime.utcnow() - timedelta(minutes=window_minutes)
        recent_trades = [t for t in trades if t.timestamp > cutoff]
        
        return self.compute_legacy_miro(recent_trades)
    
    def create_miro_point(
        self,
        legacy_totals: Dict[str, float],
        current_totals: Dict[str, float],
        timestamp: Optional[datetime] = None
    ) -> tuple:
        """
        Create MIRO point objects for both models.
        
        Returns:
            Tuple of (legacy_point, current_point)
        """
        ts = timestamp or datetime.utcnow()
        
        legacy_point = MiroPoint(
            ts=ts,
            total=round(legacy_totals["total"], 0),
            calls=round(legacy_totals["calls"], 0),
            puts=round(legacy_totals["puts"], 0),
            nextExpiry=round(legacy_totals["nextExpiry"], 0),
            retail=round(legacy_totals["retail"], 0)
        )
        
        current_point = MiroPoint(
            ts=ts,
            total=round(current_totals["total"], 0),
            calls=round(current_totals["calls"], 0),
            puts=round(current_totals["puts"], 0),
            nextExpiry=round(current_totals["nextExpiry"], 0),
            retail=round(current_totals["retail"], 0)
        )
        
        return legacy_point, current_point
    
    def update_miro_series(self, state, window_minutes: int = 30):
        """
        Update MIRO series in state with new aggregated point.
        Called periodically (e.g., every 10 seconds) to append new points.
        """
        all_trades = state.miro_trades
        
        # Compute both models
        legacy_totals = self.compute_legacy_miro(all_trades)
        current_totals = self.compute_current_miro(all_trades, window_minutes)
        
        # Create points
        legacy_point, current_point = self.create_miro_point(
            legacy_totals, current_totals
        )
        
        # Append to series
        state.miro_legacy_points.append(legacy_point)
        state.miro_current_points.append(current_point)
        
        # Trim old points (keep last 4 hours of data points)
        cutoff = datetime.utcnow() - timedelta(hours=4)
        state.miro_legacy_points = [
            p for p in state.miro_legacy_points if p.ts > cutoff
        ]
        state.miro_current_points = [
            p for p in state.miro_current_points if p.ts > cutoff
        ]
        
        # Update 30-day range tracking based on current values
        current_total = current_totals["total"]
        state.miro_30d_max = max(state.miro_30d_max, current_total)
        state.miro_30d_min = min(state.miro_30d_min, current_total)
