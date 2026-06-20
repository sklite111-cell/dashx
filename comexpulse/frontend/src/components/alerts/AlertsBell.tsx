import { Bell } from 'lucide-react';
import { useAlertsStore } from '../../stores/useAlertsStore';

export default function AlertsBell() {
  const unreadCount = useAlertsStore((state) => state.unreadCount);
  const markRead = useAlertsStore((state) => state.markRead);

  return (
    <button 
      className="relative p-2 hover:bg-background rounded-md transition-colors"
      onClick={markRead}
    >
      <Bell className={`w-5 h-5 ${unreadCount > 0 ? 'text-brand' : 'text-text-secondary'}`} />
      {unreadCount > 0 && (
        <span className="absolute top-1 right-1 w-4 h-4 bg-red-500 rounded-full text-[10px] flex items-center justify-center text-white">
          {unreadCount > 9 ? '9+' : unreadCount}
        </span>
      )}
    </button>
  );
}
