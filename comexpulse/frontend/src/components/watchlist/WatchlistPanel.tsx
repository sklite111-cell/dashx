import type { WatchlistItem } from '../../api/types';
import { Star, X } from 'lucide-react';

interface WatchlistPanelProps {
  items: WatchlistItem[];
}

export default function WatchlistPanel({ items }: WatchlistPanelProps) {
  return (
    <div className="p-4">
      <h2 className="text-sm font-semibold text-text-secondary mb-3 uppercase tracking-wider">Watchlist</h2>
      
      {/* Header */}
      <div className="grid grid-cols-5 gap-2 text-xs text-text-secondary mb-2 px-2">
        <span className="col-span-1">Symbol</span>
        <span className="col-span-1 text-right">Last</span>
        <span className="col-span-1 text-right">Chg</span>
        <span className="col-span-2 text-center">MIRO Signal</span>
      </div>

      {/* Rows */}
      <div className="space-y-1">
        {items.map((item) => (
          <div
            key={item.symbol}
            className="grid grid-cols-5 gap-2 items-center py-2 px-2 hover:bg-background rounded-md cursor-pointer transition-colors group"
          >
            {/* Symbol */}
            <div className="col-span-1 flex items-center gap-2">
              <button className="opacity-0 group-hover:opacity-100 transition-opacity">
                <Star className={`w-3 h-3 ${['GC', 'SI'].includes(item.symbol) ? 'fill-brand text-brand' : 'text-text-secondary'}`} />
              </button>
              <span className="font-medium text-sm">{item.symbol}</span>
            </div>

            {/* Last Price */}
            <span className="col-span-1 text-right font-mono text-sm">
              {item.last.toFixed(item.symbol.includes('SI') || item.symbol.includes('SIL') ? 2 : 1)}
            </span>

            {/* Change */}
            <span className={`col-span-1 text-right font-mono text-xs ${item.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
              {item.change >= 0 ? '+' : ''}{item.changePct.toFixed(2)}%
            </span>

            {/* MIRO Signal Gauge Placeholder */}
            <div className="col-span-2 flex items-center justify-center">
              <div className="w-full h-4 bg-background rounded-full relative overflow-hidden">
                <div 
                  className="absolute inset-y-1 left-1 right-1 rounded-full bg-gradient-to-r from-red-500/30 via-yellow-500/30 to-green-500/30"
                  style={{
                    left: `${Math.max(0, Math.min(50 + (item.miroValue / 10000), 90))}%`,
                    width: '10%'
                  }}
                />
                <div 
                  className={`absolute top-1/2 -translate-y-1/2 w-3 h-3 rounded-full border-2 ${item.miroValue >= 0 ? 'border-green-400 bg-green-400/20' : 'border-red-400 bg-red-400/20'}`}
                  style={{
                    left: `${Math.max(5, Math.min(50 + (item.miroValue / 5000), 95))}%`
                  }}
                />
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
