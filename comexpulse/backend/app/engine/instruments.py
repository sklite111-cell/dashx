# Instrument definitions (Section 5 - Instrument Universe)

from app.models.schemas import Instrument


INSTRUMENTS = {
    "GC": Instrument(
        symbol="GC",
        name="COMEX Gold Futures (100 oz)",
        exchange="COMEX",
        assetClass="future",
        contractMultiplier=100,
        tickSize=0.10,
        tickValue=10.0,
    ),
    "MGC": Instrument(
        symbol="MGC",
        name="Micro Gold Futures (10 oz)",
        exchange="COMEX",
        assetClass="future",
        contractMultiplier=10,
        tickSize=0.10,
        tickValue=1.0,
    ),
    "SI": Instrument(
        symbol="SI",
        name="COMEX Silver Futures (5,000 oz)",
        exchange="COMEX",
        assetClass="future",
        contractMultiplier=5000,
        tickSize=0.005,
        tickValue=25.0,
    ),
    "SIL": Instrument(
        symbol="SIL",
        name="Micro Silver Futures (1,000 oz)",
        exchange="COMEX",
        assetClass="future",
        contractMultiplier=1000,
        tickSize=0.005,
        tickValue=5.0,
    ),
    "GLD": Instrument(
        symbol="GLD",
        name="SPDR Gold Shares (ETF proxy)",
        exchange="NYSE Arca",
        assetClass="etf",
        contractMultiplier=1,
        tickSize=0.01,
        tickValue=0.01,
    ),
    "SLV": Instrument(
        symbol="SLV",
        name="iShares Silver Trust (ETF proxy)",
        exchange="NYSE Arca",
        assetClass="etf",
        contractMultiplier=1,
        tickSize=0.01,
        tickValue=0.01,
    ),
    "IAU": Instrument(
        symbol="IAU",
        name="iShares Gold Trust (ETF proxy)",
        exchange="NYSE Arca",
        assetClass="etf",
        contractMultiplier=1,
        tickSize=0.01,
        tickValue=0.01,
    ),
}

# Seed prices for simulation initialization
SEED_PRICES = {
    "GC": 4250.0,
    "MGC": 4250.0,
    "SI": 48.0,
    "SIL": 48.0,
    "GLD": 396.0,
    "SLV": 44.0,
    "IAU": 78.0,
}

# Annualized volatility for price simulation (Gold ~15%, Silver ~28%)
VOLATILITIES = {
    "GC": 0.15,
    "MGC": 0.15,
    "SI": 0.28,
    "SIL": 0.28,
    "GLD": 0.15,
    "SLV": 0.28,
    "IAU": 0.15,
}

# Strike spacing for options chain generation
STRIKE_SPACING = {
    "GC": 25.0,
    "MGC": 25.0,
    "SI": 0.5,
    "SIL": 0.5,
    "GLD": 5.0,
    "SLV": 1.0,
    "IAU": 2.0,
}

# Round number clusters for OI injection (creates meaningful walls)
OI_CLUSTERS = {
    "GC": [4000, 4250, 4500, 4750],
    "MGC": [4000, 4250, 4500, 4750],
    "SI": [40, 45, 50, 55],
    "SIL": [40, 45, 50, 55],
    "GLD": [380, 400, 420, 440],
    "SLV": [40, 45, 50, 55],
    "IAU": [70, 80, 90, 100],
}
