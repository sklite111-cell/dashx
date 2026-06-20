// API types matching backend Pydantic schemas

export interface Instrument {
  symbol: string;
  name: string;
  exchange: string;
  assetClass: 'future' | 'etf';
  contractMultiplier: number;
  tickSize: number;
  tickValue: number;
}

export interface Quote {
  symbol: string;
  last: number;
  change: number;
  changePct: number;
  sessionOpen: number;
  sessionHigh: number;
  sessionLow: number;
  ts: string;
}

export interface MiroPoint {
  ts: string;
  total: number;
  calls: number;
  puts: number;
  nextExpiry: number;
  retail: number;
}

export interface MiroSignal {
  range30d: [number, number];
  range5d: [number, number];
  current: number;
}

export interface WatchlistItem {
  symbol: string;
  name: string;
  last: number;
  change: number;
  changePct: number;
  miroValue: number;
  miroSignal: MiroSignal;
  callWall: number;
  putWall: number;
}

export interface KeyLevels {
  symbol: string;
  expiry: 'front' | 'all';
  callWall: number;
  putWall: number;
  gammaFlip: number;
  hedgeWall: number;
  keyGammaStrike: number;
  miroRange30d: [number, number];
  asOf: string;
}

export interface GexBar {
  strike: number;
  callGamma: number;
  putGamma: number;
  netGamma: number;
}

export interface AlertEvent {
  id: string;
  symbol: string;
  alertType: 'put_wall_breach' | 'call_wall_breach' | 'gamma_flip_cross' | 'flow_alert';
  level: number | null;
  price: number | null;
  ts: string;
  message: string;
}

export interface MiroSeriesData {
  symbol: string;
  model: 'legacy' | 'current';
  view: 'total' | 'putcall';
  points: MiroPoint[];
}

export type WebSocketMessage = 
  | { type: 'snapshot'; quote: Quote; miroSeries: { legacy: MiroSeriesData; current: MiroSeriesData }; levels: KeyLevels }
  | { type: 'quote'; symbol: string; last: number; change: number; changePct: number; ts: string }
  | { type: 'miro_point'; symbol: string; model: 'legacy' | 'current'; ts: string; total: number; calls: number; puts: number; nextExpiry: number; retail: number }
  | { type: 'levels_update'; symbol: string; callWall: number; putWall: number; gammaFlip: number; hedgeWall: number; keyGammaStrike: number; asOf: string }
  | { type: 'alert'; id: string; symbol: string; alertType: string; level: number | null; price: number | null; ts: string; message: string }
  | { type: 'ping' };
