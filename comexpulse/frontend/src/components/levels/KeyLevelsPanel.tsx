import type { KeyLevels } from '../../api/types';

interface KeyLevelsPanelProps {
  levels: KeyLevels;
}

export default function KeyLevelsPanel({ levels }: KeyLevelsPanelProps) {
  const formatLevel = (value: number, symbol: string) => {
    return value.toFixed(symbol === 'GC' || symbol === 'MGC' ? 1 : 2);
  };

  const levelsData = [
    { label: 'Call Wall', value: levels.callWall, color: 'text-red-400' },
    { label: 'Put Wall', value: levels.putWall, color: 'text-teal-400' },
    { label: 'Gamma Flip', value: levels.gammaFlip, color: 'text-white' },
    { label: 'Hedge Wall', value: levels.hedgeWall, color: 'text-brand' },
    { label: 'Key Gamma Strike', value: levels.keyGammaStrike, color: 'text-purple-400' },
  ];

  return (
    <div>
      <h3 className="text-sm font-medium text-text-secondary mb-3">Key Levels</h3>
      
      <div className="space-y-3">
        {levelsData.map((level) => (
          <div key={level.label} className="flex items-center justify-between">
            <span className="text-xs text-text-secondary">{level.label}</span>
            <span className={`font-mono text-sm ${level.color}`}>
              {formatLevel(level.value, levels.symbol)}
            </span>
          </div>
        ))}
      </div>

      {/* 30-Day MIRO Range */}
      <div className="mt-4 pt-4 border-t border-border">
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs text-text-secondary">30-Day MIRO Range</span>
          <span className="font-mono text-xs text-text-secondary">
            {Math.round(levels.miroRange30d[0]).toLocaleString()} / {Math.round(levels.miroRange30d[1]).toLocaleString()}
          </span>
        </div>
      </div>

      {/* As of timestamp */}
      <div className="mt-4 pt-4 border-t border-border">
        <span className="text-xs text-text-secondary">
          As of: {new Date(levels.asOf).toLocaleTimeString()}
        </span>
      </div>
    </div>
  );
}
