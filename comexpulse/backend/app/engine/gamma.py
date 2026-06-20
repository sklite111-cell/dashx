# Gamma calculation using Black-76 model for options on futures
# Section 9.3

import numpy as np
from scipy.stats import norm


def black76_gamma(forward: float, strike: float, volatility: float, time_to_expiry: float) -> float:
    """
    Calculate gamma for an option on a futures contract using Black-76 model.
    
    Args:
        forward: Futures price (forward)
        strike: Option strike price
        volatility: Annualized implied volatility
        time_to_expiry: Time to expiry in years
    
    Returns:
        Gamma per contract
    """
    if time_to_expiry <= 0 or volatility <= 0 or forward <= 0:
        return 0.0
    
    # d1 = [ln(F/K) + (σ²/2)·T] / (σ·√T)
    d1 = (np.log(forward / strike) + (volatility ** 2) / 2 * time_to_expiry) / (volatility * np.sqrt(time_to_expiry))
    
    # Gamma = φ(d1) / (F · σ · √T)
    gamma = norm.pdf(d1) / (forward * volatility * np.sqrt(time_to_expiry))
    
    return gamma


def calculate_dollar_gamma(
    gamma: float,
    open_interest: float,
    contract_multiplier: float,
    forward: float,
    vol_pct_move: float = 0.01
) -> float:
    """
    Calculate dollar gamma exposure for a given strike.
    
    Dollar gamma = Gamma × OpenInterest × ContractMultiplier × F² × 0.01
    This represents the dollar change in delta for a 1% move in the underlying.
    
    Args:
        gamma: Gamma per contract
        open_interest: Number of contracts
        contract_multiplier: Contract size (e.g., 100 for GC)
        forward: Current futures price
        vol_pct_move: Volatility move in percent (default 1%)
    
    Returns:
        Dollar gamma exposure
    """
    dollar_gamma = gamma * open_interest * contract_multiplier * (forward ** 2) * vol_pct_move
    return dollar_gamma


def compute_net_gamma_by_strike(
    strikes: list,
    call_oi: dict,
    put_oi: dict,
    forward: float,
    volatility: float,
    time_to_expiry: float,
    contract_multiplier: float,
    dealer_short_convention: bool = True
) -> dict:
    """
    Compute net gamma exposure across all strikes.
    
    Sign convention (dealer_short_convention=True):
    - Call OI contributes positive net dealer gamma (dealers are short calls to customers)
    - Put OI contributes negative net dealer gamma (dealers are short puts to customers)
    Net gamma at strike = callGEX - putGEX
    
    Args:
        strikes: List of strike prices
        call_oi: Dict mapping strike to call open interest
        put_oi: Dict mapping strike to put open interest
        forward: Current futures price
        volatility: Implied volatility
        time_to_expiry: Time to expiry in years
        contract_multiplier: Contract size
        dealer_short_convention: If True, dealers are short options (standard assumption)
    
    Returns:
        Dict with 'call_gamma', 'put_gamma', 'net_gamma' arrays
    """
    call_gammas = []
    put_gammas = []
    net_gammas = []
    
    for strike in strikes:
        # Calculate raw gamma per contract
        raw_gamma = black76_gamma(forward, strike, volatility, time_to_expiry)
        
        # Get open interest at this strike
        call_oi_at_strike = call_oi.get(strike, 0)
        put_oi_at_strike = put_oi.get(strike, 0)
        
        # Convert to dollar gamma
        call_dollar_gamma = calculate_dollar_gamma(raw_gamma, call_oi_at_strike, contract_multiplier, forward)
        put_dollar_gamma = calculate_dollar_gamma(raw_gamma, put_oi_at_strike, contract_multiplier, forward)
        
        # Apply sign convention
        if dealer_short_convention:
            # Dealers short calls = positive gamma, short puts = negative gamma
            net = call_dollar_gamma - put_dollar_gamma
        else:
            # Opposite convention
            net = put_dollar_gamma - call_dollar_gamma
        
        call_gammas.append(call_dollar_gamma)
        put_gammas.append(put_dollar_gamma)
        net_gammas.append(net)
    
    return {
        'strikes': strikes,
        'call_gamma': call_gammas,
        'put_gamma': put_gammas,
        'net_gamma': net_gammas
    }


def find_gamma_levels(
    strikes: list,
    net_gammas: list,
    current_price: float
) -> dict:
    """
    Derive key gamma levels from the gamma-by-strike curve.
    
    Args:
        strikes: List of strike prices
        net_gammas: List of net gamma values at each strike
        current_price: Current underlying price
    
    Returns:
        Dict with call_wall, put_wall, gamma_flip, key_gamma_strike
    """
    # Find Call Wall: max positive net gamma above current price
    above_price = [(s, g) for s, g in zip(strikes, net_gammas) if s > current_price]
    if above_price:
        call_wall_strike, _ = max(above_price, key=lambda x: x[1])
    else:
        call_wall_strike = max(strikes)
    
    # Find Put Wall: max negative (most negative) net gamma below current price
    below_price = [(s, g) for s, g in zip(strikes, net_gammas) if s < current_price]
    if below_price:
        put_wall_strike, _ = min(below_price, key=lambda x: x[1])
    else:
        put_wall_strike = min(strikes)
    
    # Find Key Gamma Strike: largest absolute net gamma
    max_abs_idx = np.argmax(np.abs(net_gammas))
    key_gamma_strike = strikes[max_abs_idx]
    
    # Find Gamma Flip: where cumulative net gamma crosses zero
    # Sum net gamma from low strikes to high, find where it crosses zero
    cumulative = np.cumsum(net_gammas)
    
    # Find crossing point
    flip_idx = None
    for i in range(len(cumulative) - 1):
        if cumulative[i] * cumulative[i + 1] < 0:  # Sign change
            flip_idx = i
            break
    
    if flip_idx is not None:
        # Linear interpolation between strikes
        c1, c2 = cumulative[flip_idx], cumulative[flip_idx + 1]
        s1, s2 = strikes[flip_idx], strikes[flip_idx + 1]
        if c2 != c1:
            gamma_flip = s1 + (s2 - s1) * abs(c1) / (abs(c2) + abs(c1))
        else:
            gamma_flip = (s1 + s2) / 2
    else:
        # No crossing found, use midpoint
        gamma_flip = (min(strikes) + max(strikes)) / 2
    
    # Hedge Wall: simplified - weighted midpoint between gamma flip and second-largest |gamma|
    sorted_by_abs = sorted(enumerate(net_gammas), key=lambda x: abs(x[1]), reverse=True)
    if len(sorted_by_abs) >= 2:
        second_largest_idx = sorted_by_abs[1][0]
        second_largest_strike = strikes[second_largest_idx]
        hedge_wall = (gamma_flip * 0.6 + second_largest_strike * 0.4)
    else:
        hedge_wall = gamma_flip
    
    return {
        'call_wall': call_wall_strike,
        'put_wall': put_wall_strike,
        'gamma_flip': gamma_flip,
        'hedge_wall': hedge_wall,
        'key_gamma_strike': key_gamma_strike
    }
