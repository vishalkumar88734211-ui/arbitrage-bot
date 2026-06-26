import { useEffect, useReducer } from 'react';
import axios from 'axios';
import Portfolio from './components/Portfolio';
import TradeHistory from './components/TradeHistory';
import RunningTradeCard from './components/RunningTrade';
import ControlPanel from './components/ControlPanel';
import { useWebSocket } from './hooks/useWebSocket';
import type { Portfolio as PortfolioType, Trade, RunningTrade, BotStatus, WSMessage } from './types';

const API_BASE = 'http://localhost:8000';
const WS_URL = 'ws://localhost:8000/api/ws';

interface State {
  portfolio: PortfolioType;
  trades: Trade[];
  runningTrade: RunningTrade | null;
  status: BotStatus;
}

const initialState: State = {
  portfolio: {
    delta_balance: 0,
    coinswitch_balance: 0,
    combined_value: 0,
    current_pnl: 0,
    today_profit: 0,
  },
  trades: [],
  runningTrade: null,
  status: {
    status: 'stopped',
    uptime_seconds: 0,
    last_error: null,
  },
};

type Action =
  | { type: 'SET_PORTFOLIO'; data: PortfolioType }
  | { type: 'SET_TRADES'; data: Trade[] }
  | { type: 'SET_RUNNING_TRADE'; data: RunningTrade }
  | { type: 'SET_STATUS'; data: BotStatus };

function reducer(state: State, action: Action): State {
  switch (action.type) {
    case 'SET_PORTFOLIO':
      return { ...state, portfolio: action.data };
    case 'SET_TRADES':
      return { ...state, trades: action.data };
    case 'SET_RUNNING_TRADE':
      return { ...state, runningTrade: action.data };
    case 'SET_STATUS':
      return { ...state, status: action.data };
    default:
      return state;
  }
}

export default function App() {
  const [state, dispatch] = useReducer(reducer, initialState);
  const { connected, messages } = useWebSocket(WS_URL);

  // Process WebSocket messages
  useEffect(() => {
    if (messages.length === 0) return;
    const msg = messages[messages.length - 1];

    switch (msg.type) {
      case 'portfolio':
        dispatch({ type: 'SET_PORTFOLIO', data: msg.data });
        break;
      case 'trades':
        if (msg.data?.trades) {
          dispatch({ type: 'SET_TRADES', data: msg.data.trades });
        }
        break;
      case 'running_trade':
        dispatch({ type: 'SET_RUNNING_TRADE', data: msg.data });
        break;
      case 'status':
        dispatch({ type: 'SET_STATUS', data: msg.data });
        break;
    }
  }, [messages]);

  // Fetch initial data via REST
  useEffect(() => {
    const fetchInitial = async () => {
      try {
        const [portfolioRes, tradesRes, statusRes, runningRes] = await Promise.all([
          axios.get(`${API_BASE}/api/portfolio`),
          axios.get(`${API_BASE}/api/trades`),
          axios.get(`${API_BASE}/api/status`),
          axios.get(`${API_BASE}/api/running`),
        ]);
        dispatch({ type: 'SET_PORTFOLIO', data: portfolioRes.data });
        dispatch({ type: 'SET_TRADES', data: tradesRes.data });
        dispatch({ type: 'SET_STATUS', data: statusRes.data });
        if (runningRes.data?.trades?.length > 0) {
          dispatch({ type: 'SET_RUNNING_TRADE', data: runningRes.data.trades[0] });
        }
      } catch (e) {
        console.log('Backend not reachable yet, waiting for WebSocket...');
      }
    };
    fetchInitial();
    const interval = setInterval(fetchInitial, 15000);
    return () => clearInterval(interval);
  }, []);

  // Bot control handlers
  const handleStart = async () => {
    try { await axios.post(`${API_BASE}/api/bot/start`); } catch (e) { console.error(e); }
  };
  const handlePause = async () => {
    try { await axios.post(`${API_BASE}/api/bot/pause`); } catch (e) { console.error(e); }
  };
  const handleResume = async () => {
    try { await axios.post(`${API_BASE}/api/bot/resume`); } catch (e) { console.error(e); }
  };
  const handleEmergencyClose = async () => {
    if (window.confirm('Are you sure? This will close ALL positions immediately!')) {
      try { await axios.post(`${API_BASE}/api/bot/emergency-close`); } catch (e) { console.error(e); }
    }
  };

  return (
    <div className="min-h-screen bg-gray-900 p-6">
      {/* Header */}
      <header className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-white">
              Crypto Arbitrage Bot
            </h1>
            <p className="text-gray-400 mt-1">
              Delta Exchange x CoinSwitch Funding Rate Arbitrage
            </p>
          </div>
          <div className="flex items-center gap-3">
            <span className={`px-3 py-1 rounded-full text-sm font-medium ${
              connected ? 'bg-green-900/50 text-green-400 border border-green-500/30' : 'bg-red-900/50 text-red-400 border border-red-500/30'
            }`}>
              {connected ? 'Live' : 'Offline'}
            </span>
          </div>
        </div>
      </header>

      {/* Dashboard Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column - Portfolio + Controls */}
        <div className="space-y-6">
          <Portfolio portfolio={state.portfolio} />
          <ControlPanel
            status={state.status}
            connected={connected}
            onStart={handleStart}
            onPause={handlePause}
            onResume={handleResume}
            onEmergencyClose={handleEmergencyClose}
          />
        </div>

        {/* Middle Column - Running Trade */}
        <div className="space-y-6">
          <RunningTradeCard trade={state.runningTrade} />
        </div>

        {/* Right Column - Trade History */}
        <div>
          <TradeHistory trades={state.trades} />
        </div>
      </div>
    </div>
  );
}
