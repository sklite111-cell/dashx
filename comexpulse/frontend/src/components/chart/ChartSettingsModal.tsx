import { X } from 'lucide-react';
import { useDashboardStore } from '../../stores/useDashboardStore';

interface ChartSettingsModalProps {
  onClose: () => void;
}

export default function ChartSettingsModal({ onClose }: ChartSettingsModalProps) {
  const model = useDashboardStore((state) => state.model);
  const setModel = useDashboardStore((state) => state.setModel);
  const view = useDashboardStore((state) => state.view);
  const setView = useDashboardStore((state) => state.setView);
  const filters = useDashboardStore((state) => state.filters);
  const setFilter = useDashboardStore((state) => state.setFilter);
  const window = useDashboardStore((state) => state.window);
  const setWindow = useDashboardStore((state) => state.setWindow);

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div className="bg-surface rounded-lg border border-border w-full max-w-md p-6">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-lg font-semibold">MIRO Settings</h2>
          <button onClick={onClose} className="p-1 hover:bg-background rounded-md transition-colors">
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Model */}
        <div className="mb-6">
          <label className="text-sm text-text-secondary block mb-2">Model</label>
          <div className="flex gap-2">
            <button
              onClick={() => setModel('legacy')}
              className={`flex-1 px-4 py-2 rounded-md border ${
                model === 'legacy'
                  ? 'bg-brand text-background border-brand'
                  : 'bg-background text-text-secondary border-border hover:border-brand'
              }`}
            >
              Legacy
            </button>
            <button
              onClick={() => setModel('current')}
              className={`flex-1 px-4 py-2 rounded-md border ${
                model === 'current'
                  ? 'bg-brand text-background border-brand'
                  : 'bg-background text-text-secondary border-border hover:border-brand'
              }`}
            >
              Current
            </button>
          </div>
        </div>

        {/* View */}
        <div className="mb-6">
          <label className="text-sm text-text-secondary block mb-2">View</label>
          <div className="flex gap-2">
            <button
              onClick={() => setView('total')}
              className={`flex-1 px-4 py-2 rounded-md border ${
                view === 'total'
                  ? 'bg-brand text-background border-brand'
                  : 'bg-background text-text-secondary border-border hover:border-brand'
              }`}
            >
              Total
            </button>
            <button
              onClick={() => setView('putcall')}
              className={`flex-1 px-4 py-2 rounded-md border ${
                view === 'putcall'
                  ? 'bg-brand text-background border-brand'
                  : 'bg-background text-text-secondary border-border hover:border-brand'
              }`}
            >
              Put/Call
            </button>
          </div>
        </div>

        {/* Filters */}
        <div className="mb-6">
          <label className="text-sm text-text-secondary block mb-2">Filters</label>
          <div className="space-y-2">
            <label className="flex items-center gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={filters.allTrades}
                onChange={(e) => setFilter('allTrades', e.target.checked)}
                className="w-4 h-4 rounded border-border bg-background"
              />
              <span className="text-sm">All Trades</span>
            </label>
            <label className="flex items-center gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={filters.nextExpiry}
                onChange={(e) => setFilter('nextExpiry', e.target.checked)}
                className="w-4 h-4 rounded border-border bg-background"
              />
              <span className="text-sm">Next Expiry</span>
            </label>
            <label className="flex items-center gap-3 cursor-pointer">
              <input
                type="checkbox"
                checked={filters.retailOnly}
                onChange={(e) => setFilter('retailOnly', e.target.checked)}
                className="w-4 h-4 rounded border-border bg-background"
              />
              <span className="text-sm">Retail Only</span>
            </label>
          </div>
        </div>

        {/* Rolling Window (only for Current model) */}
        <div className="mb-6">
          <label className="text-sm text-text-secondary block mb-2">Rolling Window</label>
          <select
            value={window}
            onChange={(e) => setWindow(e.target.value as '5m' | '10m' | '30m' | '60m')}
            disabled={model !== 'current'}
            className="w-full bg-background border border-border rounded-md px-3 py-2 text-sm disabled:opacity-50"
          >
            <option value="5m">5 minutes</option>
            <option value="10m">10 minutes</option>
            <option value="30m">30 minutes</option>
            <option value="60m">60 minutes</option>
          </select>
        </div>

        {/* Actions */}
        <div className="flex justify-end gap-3 pt-4 border-t border-border">
          <button
            onClick={onClose}
            className="px-4 py-2 text-sm text-text-secondary hover:text-text transition-colors"
          >
            Cancel
          </button>
          <button
            onClick={onClose}
            className="px-4 py-2 text-sm bg-brand text-background rounded-md hover:bg-brand/90 transition-colors"
          >
            Update
          </button>
        </div>
      </div>
    </div>
  );
}
