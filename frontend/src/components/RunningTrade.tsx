import { useState, useEffect } from 'react';
import type { RunningTrade } from '../types';

interface Props {
  trade: RunningTrade | null;
}

export default function RunningTradeCard({ trade }: Props) {
  const [countdown, setCountdown] = useState(0);

  useEffect(() => {
    if (!trade) return;
    setCountdown(trade.time_remaining_seconds);
    const interval = setInterval(() => {
      setCountdown(prev => (prev > 0 ? prev - 1 : 0));
    }, 1000);
    return () => clearInterval(interval);
  }, [trade]);

  const formatCountdown = (seconds: number) => {
    const m = Math.floor(seconds / 60);
    const s = seconds % 60;
    return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
  };

  if (!trade) {
    return (
      <div className="bg-gray-800 rounded-xl p-6 shadow-lg">
        <h2 className="text-xl font-bold mb-4 text-blue-400">Running Trade</h2>
        <p className="text-gray-500 text-center py-8">No active trade</p>
      </div>
    );
  }

  return (
    <div className="bg-gray-800 rounded-xl p-6 shadow-lg border border-yellow-500/30">
      <h2 className="text-xl font-bold mb-4 text-yellow-400">
        Running Trade - {trade.coin}
      </h2>
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-gray-700 rounded-lg p-3">
          <p className="text-gray-400 text-xs">Delta Exchange</p>
          <p className={`text-lg font-bold ${trade.delta_side === 'long' ? 'text-green-400' : 'text-red-400'}`}>
            {trade.delta_side.toUpperCase()}
          </p>
        </div>
        <div className="bg-gray-700 rounded-lg p-3">
          <p className="text-gray-400 text-xs">CoinSwitch</p>
          <p className={`text-lg font-bold ${trade.coinswitch_side === 'long' ? 'text-green-400' : 'text-red-400'}`}>
            {trade.coinswitch_side.toUpperCase()}
          </p>
        </div>
        <div className="bg-gray-700 rounded-lg p-3">
          <p className="text-gray-400 text-xs">Notional Value</p>
          <p className="text-lg font-bold text-white">
            ${trade.notional_value.toLocaleString(undefined, { minimumFractionDigits: 2 })}
          </p>
        </div>
        <div className="bg-gray-700 rounded-lg p-3">
          <p className="text-gray-400 text-xs">Leverage</p>
          <p className="text-lg font-bold text-cyan-400">{trade.leverage}x</p>
        </div>
        <div className="bg-gray-700 rounded-lg p-3">
          <p className="text-gray-400 text-xs">Time to Funding</p>
          <p className="text-lg font-bold text-orange-400 font-mono">
            {formatCountdown(countdown)}
          </p>
        </div>
        <div className="bg-gray-700 rounded-lg p-3">
          <p className="text-gray-400 text-xs">Current P&L</p>
          <p className={`text-lg font-bold ${trade.current_pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
            {trade.current_pnl >= 0 ? '+' : ''}${trade.current_pnl.toFixed(2)}
          </p>
        </div>
      </div>
    </div>
  );
}
