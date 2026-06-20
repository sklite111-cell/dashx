# ComexPulse Backend Configuration

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Simulation
    SIM_SEED: Optional[int] = None  # Random seed for reproducibility
    SIMULATE_ALWAYS_LIVE: bool = True  # Ignore real-world trading hours
    TICK_INTERVAL_MS: int = 1000  # Base tick interval in milliseconds
    
    # Flow generation
    FLOW_ALERT_THRESHOLD_USD: float = 2_000_000  # $ notional threshold for flow alerts
    RETAIL_SIZE_THRESHOLD_GC: int = 10  # contracts
    RETAIL_SIZE_THRESHOLD_SI: int = 10  # contracts
    RETAIL_SIZE_THRESHOLD_MICRO: int = 25  # contracts
    
    # Alert cooldown
    ALERT_COOLDOWN_SECONDS: int = 300  # 5 minutes
    
    # MIRO aggregation
    MIRO_AGGREGATION_INTERVAL_SEC: int = 10  # seconds between MIRO points
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
