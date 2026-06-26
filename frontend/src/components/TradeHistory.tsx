import type { Trade } from '../types';

interface Props {
  trades: Trade[];
}

export default function TradeHistory({ trades }: Props) {
  const formatTime = (iso: string) => {
    if (!iso) return '-';
    try {
      return new Date(iso).toLocaleString();
    } catch {
      return iso;
    }
  };

  return (
    <div className="bg-gray-800 rounded-xl p-6 shadow-lg">
      <h2 className="text-xl font-bold mb-4 text-blue-400">Trade History</h2>
      {trades.length === 0 ? (
        <p className="text-gray-500 text-center py-8">No completed trades yet</p>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-gray-400 border-b border-gray-700">
                <th className="text-left py-2 px-2">Coin</th>
                <th className="text-left py-2 px-2">Entry Time</th>
                <th className="text-left py-2 px-2">Exit Time</th>
                <th className="text-right py-2 px-2">P&L</th>
              </tr>
            </thead>
            <tbody>
              {trades.map((trade, idx) => (
                <tr
                  key={trade.id || idx}
                  className="border-b border-gray-700/50 hover:bg-gray-700/30"
                >
                  <td className="py-3 px-2 font-medium text-white">{trade.coin}</td>
                  <td className="py-3 px-2 text-gray-300">{formatTime(trade.entry_time)}</td>
                  <td className="py-3 px-2 text-gray-300">{formatTime(trade.exit_time)}</td>
                  <td
                    className={`py-3 px-2 text-right font-bold ${
                      trade.net_profit >= 0 ? 'text-green-400' : 'text-red-400'
                    }`}
                  >
                    {trade.net_profit >= 0 ? '+' : ''}$
                    {trade.net_profit.toLocaleString(undefined, {
                      minimumFractionDigits: 2,
                      maximumFractionDigits: 2,
                    })}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
