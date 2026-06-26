import type { BotStatus as BotStatusType } from '../types';

interface Props {
  status: BotStatusType;
  connected: boolean;
  onStart: () => void;
  onPause: () => void;
  onResume: () => void;
  onEmergencyClose: () => void;
}

export default function ControlPanel({
  status,
  connected,
  onStart,
  onPause,
  onResume,
  onEmergencyClose,
}: Props) {
  const formatUptime = (seconds: number) => {
    const h = Math.floor(seconds / 3600);
    const m = Math.floor((seconds % 3600) / 60);
    const s = seconds % 60;
    return `${h}h ${m}m ${s}s`;
  };

  const statusColor = {
    running: 'bg-green-500',
    paused: 'bg-yellow-500',
    stopped: 'bg-red-500',
  };

  return (
    <div className="bg-gray-800 rounded-xl p-6 shadow-lg">
      <div className="flex items-center justify-between mb-4">
        <h2 className="text-xl font-bold text-blue-400">Controls</h2>
        <div className="flex items-center gap-2">
          <span
            className={`w-3 h-3 rounded-full ${statusColor[status.status] || 'bg-gray-500'}`}
          />
          <span className="text-sm text-gray-300 capitalize">{status.status}</span>
          <span className={`ml-2 text-xs px-2 py-0.5 rounded ${connected ? 'bg-green-900 text-green-300' : 'bg-red-900 text-red-300'}`}>
            {connected ? 'WS Connected' : 'Disconnected'}
          </span>
        </div>
      </div>

      <p className="text-gray-400 text-sm mb-4">
        Uptime: <span className="text-white font-mono">{formatUptime(status.uptime_seconds)}</span>
      </p>

      {status.last_error && (
        <div className="bg-red-900/30 border border-red-500/30 rounded-lg p-3 mb-4">
          <p className="text-red-400 text-sm">{status.last_error}</p>
        </div>
      )}

      <div className="grid grid-cols-2 gap-3">
        <button
          onClick={onStart}
          disabled={status.status === 'running'}
          className="bg-green-600 hover:bg-green-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-bold py-3 px-4 rounded-lg transition-colors"
        >
          Start Bot
        </button>
        <button
          onClick={onPause}
          disabled={status.status !== 'running'}
          className="bg-yellow-600 hover:bg-yellow-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-bold py-3 px-4 rounded-lg transition-colors"
        >
          Pause Bot
        </button>
        <button
          onClick={onResume}
          disabled={status.status !== 'paused'}
          className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 disabled:cursor-not-allowed text-white font-bold py-3 px-4 rounded-lg transition-colors"
        >
          Resume Bot
        </button>
        <button
          onClick={onEmergencyClose}
          className="bg-red-600 hover:bg-red-700 text-white font-bold py-3 px-4 rounded-lg transition-colors animate-pulse hover:animate-none"
        >
          Emergency Close All
        </button>
      </div>
    </div>
  );
}
