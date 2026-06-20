import { Link } from 'react-router-dom';
import { Bell, Search, Settings, TrendingUp } from 'lucide-react';

export default function Header() {
  return (
    <header className="h-14 border-b border-border bg-surface flex items-center px-4 justify-between">
      {/* Logo */}
      <div className="flex items-center gap-4">
        <Link to="/miro" className="flex items-center gap-2">
          <TrendingUp className="w-6 h-6 text-brand" />
          <span className="text-lg font-semibold text-text">ComexPulse</span>
        </Link>
        
        {/* Symbol Search Placeholder */}
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-secondary" />
          <input
            type="text"
            placeholder="Search symbol..."
            className="bg-background border border-border rounded-md pl-9 pr-4 py-1.5 text-sm text-text placeholder:text-text-secondary focus:outline-none focus:border-brand w-48"
          />
        </div>
      </div>

      {/* Right side */}
      <div className="flex items-center gap-4">
        {/* Model Toggle */}
        <div className="flex items-center gap-2 text-sm">
          <span className="text-text-secondary">Model:</span>
          <div className="flex bg-background rounded-md border border-border overflow-hidden">
            <button className="px-3 py-1 text-text-secondary hover:text-text transition-colors">
              Legacy
            </button>
            <button className="px-3 py-1 bg-brand text-background font-medium">
              Current
            </button>
          </div>
        </div>

        {/* Alerts Bell */}
        <button className="relative p-2 hover:bg-background rounded-md transition-colors">
          <Bell className="w-5 h-5 text-text-secondary" />
          <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
        </button>

        {/* Settings */}
        <button className="p-2 hover:bg-background rounded-md transition-colors">
          <Settings className="w-5 h-5 text-text-secondary" />
        </button>
      </div>
    </header>
  );
}
