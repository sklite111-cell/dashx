import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, ReferenceLine } from 'recharts';
import type { GexBar as GexBarType } from '../../api/types';

interface GexProfileChartProps {
  data: GexBarType[];
  currentPrice: number;
}

export default function GexProfileChart({ data, currentPrice }: GexProfileChartProps) {
  // Find call wall and put wall strikes
  const maxPositiveGamma = Math.max(...data.filter(d => d.netGamma > 0).map(d => d.netGamma), 0);
  const minNegativeGamma = Math.min(...data.filter(d => d.netGamma < 0).map(d => d.netGamma), 0);
  
  const callWallStrike = data.find(d => d.netGamma === maxPositiveGamma)?.strike;
  const putWallStrike = data.find(d => d.netGamma === minNegativeGamma)?.strike;

  const chartData = data.map(d => ({
    strike: d.strike,
    netGamma: d.netGamma,
  }));

  return (
    <div className="w-full h-full">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={chartData}>
          <XAxis 
            dataKey="strike" 
            tick={{ fill: '#9a9ba3', fontSize: 10 }}
            tickFormatter={(value) => value.toFixed(0)}
          />
          <YAxis hide />
          <Tooltip
            contentStyle={{
              backgroundColor: '#15161a',
              border: '1px solid #26272c',
              borderRadius: '4px',
            }}
            labelStyle={{ color: '#e8e8ea' }}
            formatter={(value: number) => [Math.round(value).toLocaleString(), 'Net Gamma']}
          />
          <ReferenceLine 
            x={currentPrice} 
            stroke="#e8e8ea" 
            strokeDasharray="3 3"
            label={{ value: 'Price', fill: '#e8e8ea', fontSize: 10 }}
          />
          <Bar
            dataKey="netGamma"
            fill={(entry) => {
              if (!entry) return '#34d399';
              const { netGamma } = entry.payload as typeof chartData[0];
              return netGamma >= 0 ? '#34d399' : '#ef4444';
            }}
            radius={[2, 2, 0, 0]}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
