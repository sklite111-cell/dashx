import { useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useParams, useSearchParams } from 'react-router-dom';
import { api } from './api/client';
import { useDashboardStore } from './stores/useDashboardStore';
import { useAlertsStore } from './stores/useAlertsStore';
import { useMiroStream } from './hooks/useMiroStream';

// Layout components
import Header from './components/layout/Header';
import DisclaimerBanner from './components/layout/DisclaimerBanner';
import WatchlistPanel from './components/watchlist/WatchlistPanel';
import MiroChart from './components/chart/MiroChart';
import KeyLevelsPanel from './components/levels/KeyLevelsPanel';
import GexProfileChart from './components/levels/GexProfileChart';
import AlertsBell from './components/alerts/AlertsBell';
import ChartSettingsModal from './components/chart/ChartSettingsModal';

function MetalsHubPage() {
  const [searchParams] = useSearchParams();
  const selectedSymbol = useDashboardStore((state) => state.selectedSymbol);
  const model = useDashboardStore((state) => state.model);
  const view = useDashboardStore((state) => state.view);
  const filters = useDashboardStore((state) => state.filters);
  const window = useDashboardStore((state) => state.window);
  const expiry = useDashboardStore((state) => state.expiry);
  const settingsOpen = useDashboardStore((state) => state.settingsOpen);
  const setSettingsOpen = useDashboardStore((state) => state.setSettingsOpen);
  const setSelectedSymbol = useDashboardStore((state) => state.setSelectedSymbol);
  const setModel = useDashboardStore((state) => state.setModel);
  
  const addAlert = useAlertsStore((state) => state.addAlert);

  // Initialize from URL params on mount
  useEffect(() => {
    const sym = searchParams.get('sym');
    const mdl = searchParams.get('model') as 'legacy' | 'current' | null;
    
    if (sym) setSelectedSymbol(sym);
    if (mdl) setModel(mdl);
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  // Watchlist query
  const { data: watchlist } = useQuery({
    queryKey: ['watchlist'],
    queryFn: api.getWatchlist,
    refetchInterval: 5000,
  });

  // Current symbol data
  const { data: levels } = useQuery({
    queryKey: ['levels', selectedSymbol, expiry],
    queryFn: () => api.getLevels(selectedSymbol, expiry),
    refetchInterval: 10000,
  });

  const { data: gexData } = useQuery({
    queryKey: ['gex', selectedSymbol, expiry],
    queryFn: () => api.getGex(selectedSymbol, expiry),
    refetchInterval: 10000,
  });

  // WebSocket stream
  useMiroStream(selectedSymbol, {
    onSnapshot: (snapshot) => {
      console.log('Received snapshot:', snapshot);
    },
    onQuote: (quote) => {
      // Quote updates handled by React Query polling for now
    },
    onAlert: (alert) => {
      addAlert({
        id: alert.id,
        symbol: alert.symbol,
        alertType: alert.alertType,
        level: alert.level,
        price: alert.price,
        ts: alert.ts,
        message: alert.message,
      });
    },
  });

  return (
    <div className="min-h-screen bg-background text-text flex flex-col">
      <DisclaimerBanner />
      <Header />
      
      <div className="flex flex-1 overflow-hidden">
        {/* Watchlist Panel */}
        <aside className="w-72 border-r border-border bg-surface overflow-y-auto">
          <WatchlistPanel items={watchlist || []} />
        </aside>

        {/* Main Content */}
        <main className="flex-1 flex flex-col overflow-hidden">
          {/* MIRO Chart */}
          <div className="flex-1 p-4 overflow-y-auto">
            <MiroChart symbol={selectedSymbol} />
          </div>

          {/* Bottom Panels */}
          <div className="h-64 border-t border-border grid grid-cols-3 gap-4 p-4">
            {/* GEX Profile */}
            <div className="col-span-2 bg-surface rounded-lg border border-border p-4">
              <h3 className="text-sm font-medium text-text-secondary mb-2">Gamma Exposure by Strike</h3>
              {gexData && <GexProfileChart data={gexData} currentPrice={levels?.gammaFlip || 0} />}
            </div>

            {/* Key Levels */}
            <div className="bg-surface rounded-lg border border-border p-4">
              {levels && <KeyLevelsPanel levels={levels} />}
            </div>
          </div>
        </main>

        {/* Right Sidebar - Alerts */}
        <aside className="w-16 border-l border-border bg-surface flex flex-col items-center py-4">
          <AlertsBell />
        </aside>
      </div>

      {/* Settings Modal */}
      {settingsOpen && (
        <ChartSettingsModal onClose={() => setSettingsOpen(false)} />
      )}
    </div>
  );
}

export default MetalsHubPage;
