// API client for ComexPulse backend

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '';

async function fetchApi<T>(endpoint: string): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${endpoint}`);
  if (!response.ok) {
    throw new Error(`API error: ${response.status}`);
  }
  return response.json();
}

export const api = {
  // Instruments
  getInstruments: () => fetchApi<import('./types').Instrument[]>('/api/v1/instruments'),
  
  // Watchlist
  getWatchlist: () => fetchApi<import('./types').WatchlistItem[]>('/api/v1/watchlist'),
  addToWatchlist: (symbol: string) => fetchApi<{ status: string; symbol: string }>(`/api/v1/watchlist/${symbol}`, { method: 'POST' }),
  removeFromWatchlist: (symbol: string) => fetchApi<{ status: string; symbol: string }>(`/api/v1/watchlist/${symbol}`, { method: 'DELETE' }),
  
  // Quote
  getQuote: (symbol: string) => fetchApi<import('./types').Quote>(`/api/v1/quote/${symbol}`),
  
  // MIRO
  getMiro: (symbol: string, params?: { model?: 'legacy' | 'current'; view?: 'total' | 'putcall'; window?: string }) => {
    const searchParams = new URLSearchParams();
    if (params?.model) searchParams.set('model', params.model);
    if (params?.view) searchParams.set('view', params.view);
    if (params?.window) searchParams.set('window', params.window);
    return fetchApi<import('./types').MiroSeriesData>(`/api/v1/miro/${symbol}?${searchParams}`);
  },
  
  // Levels
  getLevels: (symbol: string, expiry: 'front' | 'all' = 'front') => 
    fetchApi<import('./types').KeyLevels>(`/api/v1/levels/${symbol}?expiry=${expiry}`),
  
  // GEX
  getGex: (symbol: string, expiry: 'front' | 'all' = 'front') =>
    fetchApi<import('./types').GexBar[]>(`/api/v1/gex/${symbol}?expiry=${expiry}`),
  
  // Alerts
  getAlerts: (symbol?: string, since?: string) => {
    const searchParams = new URLSearchParams();
    if (symbol) searchParams.set('symbol', symbol);
    if (since) searchParams.set('since', since);
    return fetchApi<import('./types').AlertEvent[]>(`/api/v1/alerts?${searchParams}`);
  },
};
