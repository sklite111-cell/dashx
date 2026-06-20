// WebSocket hook for MIRO stream

import { useEffect, useRef, useCallback } from 'react';
import type { WebSocketMessage } from '../api/types';

interface UseMiroStreamOptions {
  onMessage?: (message: WebSocketMessage) => void;
  onSnapshot?: (snapshot: Extract<WebSocketMessage, { type: 'snapshot' }>) => void;
  onQuote?: (quote: Extract<WebSocketMessage, { type: 'quote' }>) => void;
  onMiroPoint?: (point: Extract<WebSocketMessage, { type: 'miro_point' }>) => void;
  onAlert?: (alert: Extract<WebSocketMessage, { type: 'alert' }>) => void;
  onLevelsUpdate?: (levels: Extract<WebSocketMessage, { type: 'levels_update' }>) => void;
}

export function useMiroStream(symbol: string, options: UseMiroStreamOptions = {}) {
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout>();
  const retryCountRef = useRef(0);
  const maxRetries = 5;

  const connect = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;

    const wsUrl = `ws://${window.location.host}/ws/miro/${symbol}`;
    const ws = new WebSocket(wsUrl);

    ws.onopen = () => {
      console.log(`WebSocket connected to ${symbol}`);
      retryCountRef.current = 0;
    };

    ws.onmessage = (event) => {
      try {
        const message: WebSocketMessage = JSON.parse(event.data);
        
        switch (message.type) {
          case 'snapshot':
            options.onSnapshot?.(message);
            break;
          case 'quote':
            options.onQuote?.(message);
            break;
          case 'miro_point':
            options.onMiroPoint?.(message);
            break;
          case 'alert':
            options.onAlert?.(message);
            break;
          case 'levels_update':
            options.onLevelsUpdate?.(message);
            break;
        }
        
        options.onMessage?.(message);
      } catch (e) {
        console.error('Error parsing WebSocket message:', e);
      }
    };

    ws.onerror = (error) => {
      console.error(`WebSocket error for ${symbol}:`, error);
    };

    ws.onclose = () => {
      console.log(`WebSocket disconnected from ${symbol}`);
      
      // Reconnect with exponential backoff
      if (retryCountRef.current < maxRetries) {
        const delay = Math.min(1000 * Math.pow(2, retryCountRef.current), 30000);
        retryCountRef.current++;
        
        reconnectTimeoutRef.current = setTimeout(() => {
          connect();
        }, delay);
      }
    };

    wsRef.current = ws;
  }, [symbol, options]);

  useEffect(() => {
    connect();

    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
    };
  }, [connect]);

  return {
    connected: wsRef.current?.readyState === WebSocket.OPEN,
    reconnect: connect,
  };
}
