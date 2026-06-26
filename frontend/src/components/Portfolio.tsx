import type { Portfolio as PortfolioType } from '../types';

interface Props {
  portfolio: PortfolioType;
}

export default function Portfolio({ portfolio }: Props) {
  return (
    <div className="bg-gray-800 rounded-xl p-6 shadow-lg">
      <h2 className="text-xl font-bold mb-4 text-blue-400">Portfolio</h2>
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-gray-700 rounded-lg p-4">
          <p className="text-gray-400 text-sm">Delta Exchange</p>
          <p className="text-2xl font-bold text-white">
            ${portfolio.delta_balance.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </p>
        </div>
        <div className="bg-gray-700 rounded-lg p-4">
          <p className="text-gray-400 text-sm">CoinSwitch</p>
          <p className="text-2xl font-bold text-white">
            ${portfolio.coinswitch_balance.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </p>
        </div>
        <div className="bg-gray-700 rounded-lg p-4">
          <p className="text-gray-400 text-sm">Combined Value</p>
          <p className="text-2xl font-bold text-cyan-400">
            ${portfolio.combined_value.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </p>
        </div>
        <div className="bg-gray-700 rounded-lg p-4">
          <p className="text-gray-400 text-sm">Current P&L</p>
          <p className={`text-2xl font-bold ${portfolio.current_pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
            {portfolio.current_pnl >= 0 ? '+' : ''}${portfolio.current_pnl.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </p>
        </div>
      </div>
      <div className="mt-4 bg-gray-700 rounded-lg p-4">
        <p className="text-gray-400 text-sm">Today's Profit</p>
        <p className={`text-3xl font-bold ${portfolio.today_profit >= 0 ? 'text-green-400' : 'text-red-400'}`}>
          {portfolio.today_profit >= 0 ? '+' : ''}${portfolio.today_profit.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
        </p>
      </div>
    </div>
  );
}
