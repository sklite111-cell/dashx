// Zustand store for alerts state

import { create } from 'zustand';
import type { AlertEvent } from '../api/types';

interface AlertsState {
  alerts: AlertEvent[];
  unreadCount: number;
  
  addAlert: (alert: AlertEvent) => void;
  markRead: () => void;
  clearAlerts: () => void;
}

export const useAlertsStore = create<AlertsState>((set) => ({
  alerts: [],
  unreadCount: 0,
  
  addAlert: (alert) => set((state) => ({
    alerts: [alert, ...state.alerts].slice(0, 50), // Keep last 50
    unreadCount: state.unreadCount + 1
  })),
  
  markRead: () => set({ unreadCount: 0 }),
  
  clearAlerts: () => set({ alerts: [], unreadCount: 0 }),
}));
