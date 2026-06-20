# ComexPulse Backend - Main FastAPI Application

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from typing import Optional, List
from datetime import datetime
import asyncio
import json

from app.config import settings
from app.state.store import store, InstrumentState
from app.models.schemas import (
    Instrument, Quote, WatchlistItem, KeyLevels, GexBar, 
    AlertEvent, MiroPoint, MiroSeriesData
)
from app.engine.instruments import INSTRUMENTS, SEED_PRICES
from app.engine.price_simulator import PriceSimulator
from app.engine.options_chain import OptionsChainGenerator
from app.engine.flow_generator import FlowGenerator
from app.engine.miro_aggregator import MiroAggregator
from app.engine.alert_engine import AlertEngine
from app.engine.gamma import compute_net_gamma_by_strike, find_gamma_levels

# Create FastAPI app
app = FastAPI(
    title="ComexPulse API",
    description="Real-time COMEX Gold & Silver Options Hedging-Flow Dashboard (Mock Data)",
    version="1.0.0"
)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simulation state management
simulators: dict[str, dict] = {}
simulation_tasks: dict[str, asyncio.Task] = {}


def get_or_create_simulator(symbol: str):
    """Get or create simulator components for a symbol"""
    if symbol not in simulators:
        seed = settings.SIM_SEED
        
        # Initialize all components
        price_sim = PriceSimulator(symbol, seed)
        options_gen = OptionsChainGenerator(symbol, seed)
        flow_gen = FlowGenerator(symbol, seed)
        miro_agg = MiroAggregator(symbol)
        alert_eng = AlertEngine(symbol)
        
        # Initialize price and options chain
        price_sim.tick()  # Initial price
        price_sim.initialize_state()
        
        state = store.get_or_create_state(symbol, seed)
        options_gen.initialize_chain(price_sim.price, seed)
        
        simulators[symbol] = {
            "price": price_sim,
            "options": options_gen,
            "flow": flow_gen,
            "miro": miro_agg,
            "alert": alert_eng
        }
    
    return simulators[symbol]


async def simulation_loop(symbol: str):
    """Background task that runs the simulation for a symbol"""
    sims = get_or_create_simulator(symbol)
    state = store.get_or_create_state(symbol)
    
    tick_interval = settings.TICK_INTERVAL_MS / 1000.0
    miro_interval = settings.MIRO_AGGREGATION_INTERVAL_SEC
    last_miro_update = datetime.utcnow()
    
    while True:
        try:
            # Advance price
            new_price = sims["price"].tick(tick_interval)
            sims["price"].initialize_state()
            
            # Periodically update options chain and gamma levels
            if datetime.utcnow().second % 30 == 0:  # Every 30 seconds
                sims["options"].initialize_chain(new_price)
            
            # Generate trades
            if sims["flow"].should_generate_trade(tick_interval * 60):
                trade = sims["flow"].generate_trade(
                    new_price,
                    state.strikes,
                    is_next_expiry=(sims["price"].rng.random() < 0.3)
                )
                if trade:
                    # Add to MIRO aggregation
                    sims["miro"].add_trade(trade, state)
                    
                    # Check for flow alert
                    flow_alert = sims["alert"].check_flow_alert(trade, state)
                    if flow_alert:
                        sims["alert"].process_alerts([flow_alert])
                        # Broadcast to WebSocket subscribers
                        await broadcast_to_subscribers(state, {
                            "type": "alert",
                            **flow_alert.model_dump()
                        })
            
            # Update MIRO series periodically
            now = datetime.utcnow()
            if (now - last_miro_update).total_seconds() >= miro_interval:
                sims["miro"].update_miro_series(state)
                last_miro_update = now
                
                # Broadcast MIRO point
                latest_legacy = state.miro_legacy_points[-1] if state.miro_legacy_points else None
                if latest_legacy:
                    await broadcast_to_subscribers(state, {
                        "type": "miro_point",
                        "symbol": symbol,
                        "model": "legacy",
                        "ts": latest_legacy.ts.isoformat(),
                        "total": latest_legacy.total,
                        "calls": latest_legacy.calls,
                        "puts": latest_legacy.puts,
                        "nextExpiry": latest_legacy.nextExpiry,
                        "retail": latest_legacy.retail
                    })
            
            # Check level breaches
            breach_alerts = sims["alert"].check_level_breaches(new_price, state)
            if breach_alerts:
                sims["alert"].process_alerts(breach_alerts)
                for alert in breach_alerts:
                    await broadcast_to_subscribers(state, {
                        "type": "alert",
                        **alert.model_dump()
                    })
            
            # Broadcast quote tick
            quote = state.get_quote()
            await broadcast_to_subscribers(state, {
                "type": "quote",
                "symbol": symbol,
                "last": quote.last,
                "change": quote.change,
                "changePct": quote.changePct,
                "ts": quote.ts.isoformat()
            })
            
            await asyncio.sleep(tick_interval)
            
        except Exception as e:
            print(f"Simulation error for {symbol}: {e}")
            await asyncio.sleep(tick_interval)


async def broadcast_to_subscribers(state: InstrumentState, message: dict):
    """Broadcast a message to all WebSocket subscribers for a symbol"""
    if state.subscribers:
        message_str = json.dumps(message)
        disconnected = set()
        for ws in state.subscribers:
            try:
                await ws.send_text(message_str)
            except:
                disconnected.add(ws)
        # Remove disconnected subscribers
        state.subscribers -= disconnected


def ensure_simulation_running(symbol: str):
    """Ensure simulation task is running for a symbol"""
    if symbol not in simulation_tasks or simulation_tasks[symbol].done():
        get_or_create_simulator(symbol)
        simulation_tasks[symbol] = asyncio.create_task(simulation_loop(symbol))


# ============== REST Endpoints ==============

@app.get("/api/v1/instruments")
async def list_instruments() -> List[Instrument]:
    """List all instruments in the universe (Section 5)"""
    return list(INSTRUMENTS.values())


@app.get("/api/v1/watchlist")
async def get_watchlist() -> List[WatchlistItem]:
    """Get current watchlist with live data"""
    items = []
    for symbol in store.watchlist:
        ensure_simulation_running(symbol)
        state = store.get_or_create_state(symbol)
        quote = state.get_quote()
        levels = state.get_levels()
        
        items.append(WatchlistItem(
            symbol=symbol,
            name=INSTRUMENTS[symbol].name,
            last=quote.last,
            change=quote.change,
            changePct=quote.changePct,
            miroValue=state.miro_current_points[-1].total if state.miro_current_points else 0,
            miroSignal={
                "range30d": state.miro_30d_min,
                "range5d": (state.miro_30d_min * 0.5, state.miro_30d_max * 0.5),
                "current": state.miro_current_points[-1].total if state.miro_current_points else 0
            },
            callWall=levels.callWall,
            putWall=levels.putWall
        ))
    
    return items


@app.post("/api/v1/watchlist/{symbol}")
async def add_to_watchlist(symbol: str):
    """Add symbol to watchlist"""
    if symbol not in INSTRUMENTS:
        raise HTTPException(status_code=404, detail="Symbol not found")
    store.add_to_watchlist(symbol)
    return {"status": "added", "symbol": symbol}


@app.delete("/api/v1/watchlist/{symbol}")
async def remove_from_watchlist(symbol: str):
    """Remove symbol from watchlist"""
    store.remove_from_watchlist(symbol)
    return {"status": "removed", "symbol": symbol}


@app.get("/api/v1/quote/{symbol}")
async def get_quote(symbol: str) -> Quote:
    """Get current quote for a symbol"""
    if symbol not in INSTRUMENTS:
        raise HTTPException(status_code=404, detail="Symbol not found")
    
    ensure_simulation_running(symbol)
    state = store.get_or_create_state(symbol)
    return state.get_quote()


@app.get("/api/v1/miro/{symbol}")
async def get_miro(
    symbol: str,
    model: str = Query(default="legacy", regex="^(legacy|current)$"),
    view: str = Query(default="total", regex="^(total|putcall)$"),
    filters: Optional[str] = Query(default=None),
    window: str = Query(default="30m", regex="^(5m|10m|30m|60m)$"),
    date: Optional[str] = Query(default=None)
) -> MiroSeriesData:
    """Get MIRO time series for a symbol"""
    if symbol not in INSTRUMENTS:
        raise HTTPException(status_code=404, detail="Symbol not found")
    
    ensure_simulation_running(symbol)
    state = store.get_or_create_state(symbol)
    
    # Select appropriate series based on model
    points = state.miro_legacy_points if model == "legacy" else state.miro_current_points
    
    return MiroSeriesData(
        symbol=symbol,
        model=model,
        view=view,
        points=points
    )


@app.get("/api/v1/levels/{symbol}")
async def get_levels(
    symbol: str,
    expiry: str = Query(default="front", regex="^(front|all)$")
) -> KeyLevels:
    """Get key gamma levels for a symbol"""
    if symbol not in INSTRUMENTS:
        raise HTTPException(status_code=404, detail="Symbol not found")
    
    ensure_simulation_running(symbol)
    state = store.get_or_create_state(symbol)
    return state.get_levels(expiry)


@app.get("/api/v1/gex/{symbol}")
async def get_gex(
    symbol: str,
    expiry: str = Query(default="front", regex="^(front|all)$")
) -> List[GexBar]:
    """Get gamma exposure by strike"""
    if symbol not in INSTRUMENTS:
        raise HTTPException(status_code=404, detail="Symbol not found")
    
    ensure_simulation_running(symbol)
    state = store.get_or_create_state(symbol)
    return state.get_gex_bars(expiry)


@app.get("/api/v1/alerts")
async def get_alerts(
    symbol: Optional[str] = Query(default=None),
    since: Optional[str] = Query(default=None)
) -> List[AlertEvent]:
    """Get recent alerts"""
    since_dt = None
    if since:
        try:
            since_dt = datetime.fromisoformat(since.replace('Z', '+00:00'))
        except:
            pass
    
    return store.get_alerts(symbol, since_dt)


# ============== WebSocket Endpoint ==============

@app.websocket("/ws/miro/{symbol}")
async def websocket_miro(websocket: WebSocket, symbol: str):
    """WebSocket stream for real-time updates"""
    if symbol not in INSTRUMENTS:
        await websocket.close(code=4004, reason="Invalid symbol")
        return
    
    await websocket.accept()
    ensure_simulation_running(symbol)
    state = store.get_or_create_state(symbol)
    state.subscribers.add(websocket)
    
    try:
        # Send initial snapshot
        quote = state.get_quote()
        levels = state.get_levels()
        
        snapshot = {
            "type": "snapshot",
            "quote": quote.model_dump(),
            "miroSeries": {
                "legacy": {
                    "symbol": symbol,
                    "model": "legacy",
                    "view": "total",
                    "points": [p.model_dump() for p in state.miro_legacy_points]
                },
                "current": {
                    "symbol": symbol,
                    "model": "current",
                    "view": "total",
                    "points": [p.model_dump() for p in state.miro_current_points]
                }
            },
            "levels": levels.model_dump()
        }
        
        await websocket.send_json(snapshot)
        
        # Keep connection alive
        while True:
            try:
                # Wait for messages (mostly for heartbeat)
                await asyncio.wait_for(websocket.receive_text(), timeout=30.0)
            except asyncio.TimeoutError:
                # Send periodic ping
                await websocket.send_json({"type": "ping"})
            except WebSocketDisconnect:
                break
                
    except WebSocketDisconnect:
        pass
    finally:
        state.subscribers.discard(websocket)


# Startup/shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize simulations for default watchlist symbols on startup"""
    for symbol in ["GC", "SI"]:  # Start with primary symbols
        ensure_simulation_running(symbol)


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up simulation tasks"""
    for task in simulation_tasks.values():
        task.cancel()
