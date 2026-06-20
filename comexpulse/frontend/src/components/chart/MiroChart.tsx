import { useQuery } from '@tanstack/react-query';
import { createChart, IChartApi, ISeriesApi, Time } from 'lightweight-charts';
import { useEffect, useRef } from 'react';
import { api } from '../../api/client';
import type { MiroPoint } from '../../api/types';

interface MiroChartProps {
  symbol: string;
}

export default function MiroChart({ symbol }: MiroChartProps) {
  const chartContainerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const priceSeriesRef = useRef<ISeriesApi<'Line'>>();
  const miroSeriesRef = useRef<ISeriesApi<'Line'>>();

  // Fetch MIRO data
  const { data: miroData } = useQuery({
    queryKey: ['miro', symbol, 'legacy'],
    queryFn: () => api.getMiro(symbol, { model: 'legacy' }),
    refetchInterval: 10000,
  });

  // Fetch quote for price line
  const { data: quote } = useQuery({
    queryKey: ['quote', symbol],
    queryFn: () => api.getQuote(symbol),
    refetchInterval: 2000,
  });

  useEffect(() => {
    if (!chartContainerRef.current) return;

    // Create chart
    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { color: '#15161a' },
        textColor: '#e8e8ea',
      },
      grid: {
        vertLines: { color: '#26272c' },
        horzLines: { color: '#26272c' },
      },
      width: chartContainerRef.current.clientWidth,
      height: 400,
      timeScale: {
        timeVisible: true,
        secondsVisible: false,
      },
      rightPriceScale: {
        scaleMargins: {
          top: 0.1,
          bottom: 0.1,
        },
      },
    });

    chartRef.current = chart;

    // Price series (right axis)
    const priceSeries = chart.addLineSeries({
      color: '#e8e8ea',
      lineWidth: 2,
      priceScaleId: 'right',
      title: 'Price',
    });
    priceSeriesRef.current = priceSeries;

    // MIRO series (left axis)
    const miroSeries = chart.addLineSeries({
      color: '#a78bfa',
      lineWidth: 2,
      priceScaleId: 'left',
      title: 'MIRO',
    });
    miroSeriesRef.current = miroSeries;

    // Handle resize
    const handleResize = () => {
      if (chartContainerRef.current) {
        chart.applyOptions({ width: chartContainerRef.current.clientWidth });
      }
    };
    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      chart.remove();
    };
  }, []);

  // Update price series when quote changes
  useEffect(() => {
    if (!priceSeriesRef.current || !quote) return;

    const now = Math.floor(Date.now() / 1000) as Time;
    priceSeriesRef.current.update({
      time: now,
      value: quote.last,
    });
  }, [quote]);

  // Update MIRO series when data changes
  useEffect(() => {
    if (!miroSeriesRef.current || !miroData) return;

    const data = miroData.points.map((p: MiroPoint) => ({
      time: new Date(p.ts).getTime() / 1000 as Time,
      value: p.total,
    }));

    miroSeriesRef.current.setData(data);
  }, [miroData]);

  return (
    <div className="bg-surface rounded-lg border border-border p-4">
      {/* Symbol Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <h2 className="text-xl font-semibold">{symbol}</h2>
          {quote && (
            <>
              <span className="font-mono text-lg">
                ${quote.last.toFixed(symbol.includes('SI') || symbol.includes('SIL') ? 2 : 1)}
              </span>
              <span className={`font-mono text-sm ${quote.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                {quote.change >= 0 ? '+' : ''}{quote.changePct.toFixed(2)}%
              </span>
            </>
          )}
        </div>
        
        <div className="flex items-center gap-2">
          <button className="px-3 py-1.5 text-xs bg-background border border-border rounded-md hover:border-brand transition-colors">
            Total
          </button>
          <button className="px-3 py-1.5 text-xs text-text-secondary hover:text-text transition-colors">
            Put/Call
          </button>
          <button className="p-1.5 hover:bg-background rounded-md transition-colors">
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
          </button>
        </div>
      </div>

      {/* Chart Container */}
      <div ref={chartContainerRef} className="w-full" style={{ height: '400px' }} />
    </div>
  );
}
