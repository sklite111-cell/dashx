# Synthetic options chain generation
# Section 9.3

import numpy as np
from typing import Optional, Dict, List

from app.engine.instruments import STRIKE_SPACING, OI_CLUSTERS, SEED_PRICES
from app.state.store import store


class OptionsChainGenerator:
    """
    Generates synthetic options chains with realistic open interest distributions.
    Creates OI clusters at round numbers to produce meaningful gamma walls.
    """
    
    def __init__(self, symbol: str, seed: Optional[int] = None):
        self.symbol = symbol
        self.rng = np.random.default_rng(seed)
        
        self.strike_spacing = STRIKE_SPACING.get(symbol, 1.0)
        self.seed_price = SEED_PRICES.get(symbol, 100.0)
        self.oi_clusters = OI_CLUSTERS.get(symbol, [100])
    
    def generate_strikes(self, current_price: float, num_strikes_each_side: int = 20) -> List[float]:
        """
        Generate a list of strikes around the current price.
        
        Args:
            current_price: Current underlying price
            num_strikes_each_side: Number of strikes above and below current price
        
        Returns:
            Sorted list of strike prices
        """
        spacing = self.strike_spacing
        
        # Center strikes around current price
        center_strike = round(current_price / spacing) * spacing
        
        strikes = []
        for i in range(-num_strikes_each_side, num_strikes_each_side + 1):
            strike = center_strike + i * spacing
            if strike > 0:  # Only positive strikes
                strikes.append(strike)
        
        return sorted(strikes)
    
    def generate_open_interest(
        self,
        strikes: List[float],
        current_price: float,
        front_month_weight: float = 0.6
    ) -> tuple:
        """
        Generate synthetic open interest for calls and puts.
        
        Creates clusters at round numbers to produce meaningful gamma walls.
        
        Args:
            strikes: List of strike prices
            current_price: Current underlying price
            front_month_weight: Weight of OI in front month vs other expirations
        
        Returns:
            Tuple of (call_oi_dict, put_oi_dict)
        """
        call_oi = {}
        put_oi = {}
        
        # Base OI level depends on instrument
        base_oi = self._get_base_oi()
        
        for strike in strikes:
            # Calculate distance from current price (in strike units)
            moneyness = (strike - current_price) / current_price
            
            # Base OI decays with distance from ATM
            atm_factor = np.exp(-2 * moneyness ** 2)
            
            # Add cluster bumps at round numbers
            cluster_factor = 1.0
            for cluster in self.oi_clusters:
                if abs(strike - cluster) < self.strike_spacing * 1.5:
                    # Strong bump at cluster strikes
                    distance_from_cluster = abs(strike - cluster) / self.strike_spacing
                    cluster_factor = max(cluster_factor, 3.0 * np.exp(-distance_from_cluster ** 2))
            
            # Random noise
            noise = self.rng.lognormal(0, 0.3)
            
            # Call OI: higher for OTM calls (above current price)
            call_moneyness_factor = 1.0 + max(0, moneyness) * 2
            call_oi[strike] = base_oi * atm_factor * cluster_factor * call_moneyness_factor * noise
            
            # Put OI: higher for OTM puts (below current price)
            put_moneyness_factor = 1.0 + max(0, -moneyness) * 2
            put_oi[strike] = base_oi * atm_factor * cluster_factor * put_moneyness_factor * self.rng.lognormal(0, 0.3)
        
        return call_oi, put_oi
    
    def _get_base_oi(self) -> float:
        """Get base open interest level for this instrument"""
        base_levels = {
            "GC": 5000,
            "MGC": 500,
            "SI": 10000,
            "SIL": 1000,
            "GLD": 20000,
            "SLV": 30000,
            "IAU": 15000,
        }
        return base_levels.get(self.symbol, 1000)
    
    def initialize_chain(self, current_price: float, seed: Optional[int] = None):
        """
        Initialize or update the options chain in the store.
        
        Args:
            current_price: Current underlying price
            seed: Optional random seed for reproducibility
        """
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        
        state = store.get_or_create_state(self.symbol)
        
        # Generate strikes
        self.strikes = self.generate_strikes(current_price)
        state.strikes = self.strikes
        
        # Generate OI
        call_oi, put_oi = self.generate_open_interest(self.strikes, current_price)
        state.call_oi = call_oi
        state.put_oi = put_oi
        
        # Compute and store gamma levels
        self._update_gamma_levels(state, current_price)
    
    def _update_gamma_levels(self, state, current_price: float):
        """Update gamma-derived levels in state"""
        from app.engine.gamma import compute_net_gamma_by_strike, find_gamma_levels
        from app.engine.instruments import INSTRUMENTS
        
        inst = INSTRUMENTS.get(self.symbol)
        if not inst:
            return
        
        # Use typical volatility and time to expiry for front month
        vol = 0.20  # 20% IV
        time_to_expiry = 30 / 365  # ~30 days
        
        # Compute net gamma by strike
        gamma_data = compute_net_gamma_by_strike(
            strikes=self.strikes,
            call_oi=state.call_oi,
            put_oi=state.put_oi,
            forward=current_price,
            volatility=vol,
            time_to_expiry=time_to_expiry,
            contract_multiplier=inst.contractMultiplier
        )
        
        # Find key levels
        levels = find_gamma_levels(
            strikes=gamma_data['strikes'],
            net_gammas=gamma_data['net_gamma'],
            current_price=current_price
        )
        
        # Update state
        state.call_wall = levels['call_wall']
        state.put_wall = levels['put_wall']
        state.gamma_flip = levels['gamma_flip']
        state.hedge_wall = levels['hedge_wall']
        state.key_gamma_strike = levels['key_gamma_strike']
