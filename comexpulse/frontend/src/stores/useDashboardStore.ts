// Zustand store for dashboard state

import { create } from 'zustand';

interface DashboardState {
  // Selected symbol (from URL)
  selectedSymbol: string;
  setSelectedSymbol: (symbol: string) => void;
  
  // MIRO model
  model: 'legacy' | 'current';
  setModel: (model: 'legacy' | 'current') => void;
  
  // Chart view
  view: 'total' | 'putcall';
  setView: (view: 'total' | 'putcall') => void;
  
  // Filters
  filters: {
    allTrades: boolean;
    nextExpiry: boolean;
    retailOnly: boolean;
  };
  setFilter: (filter: keyof DashboardState['filters'], value: boolean) => void;
  
  // Rolling window (for Current model)
  window: '5m' | '10m' | '30m' | '60m';
  setWindow: (window: '5m' | '10m' | '30m' | '60m') => void;
  
  // Key levels expiry
  expiry: 'front' | 'all';
  setExpiry: (expiry: 'front' | 'all') => void;
  
  // Settings modal
  settingsOpen: boolean;
  setSettingsOpen: (open: boolean) => void;
}

export const useDashboardStore = create<DashboardState>((set) => ({
  // Default to GC (Gold)
  selectedSymbol: 'GC',
  setSelectedSymbol: (symbol) => set({ selectedSymbol: symbol }),
  
  // Default to Legacy model
  model: 'legacy',
  setModel: (model) => set({ model }),
  
  // Default to Total view
  view: 'total',
  setView: (view) => set({ view }),
  
  // Default filters
  filters: {
    allTrades: true,
    nextExpiry: false,
    retailOnly: false,
  },
  setFilter: (filter, value) => set((state) => ({
    filters: { ...state.filters, [filter]: value }
  })),
  
  // Default window
  window: '30m',
  setWindow: (window) => set({ window }),
  
  // Default expiry
  expiry: 'front',
  setExpiry: (expiry) => set({ expiry }),
  
  // Settings modal closed by default
  settingsOpen: false,
  setSettingsOpen: (settingsOpen) => set({ settingsOpen }),
}));
