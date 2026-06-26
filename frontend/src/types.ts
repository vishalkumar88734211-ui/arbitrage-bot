/** Shared types for the dashboard components */

export interface Portfolio {
  delta_balance: number;
  coinswitch_balance: number;
  combined_value: number;
  current_pnl: number;
  today_profit: number;
}

export interface Trade {
  id?: number;
  coin: string;
  entry_time: string;
  exit_time: string;
  delta_entry_price?: number;
  coinswitch_entry_price?: number;
  delta_exit_price?: number;
  coinswitch_exit_price?: number;
  quantity?: number;
  leverage?: number;
  notional_value?: number;
  direction?: string;
  funding_received?: number;
  fees_paid?: number;
  net_profit: number;
  status?: string;
}

export interface RunningTrade {
  coin: string;
  delta_side: string;
  coinswitch_side: string;
  notional_value: number;
  leverage: number;
  entry_time: string | null;
  time_remaining_seconds: number;
  current_pnl: number;
}

export interface BotStatus {
  status: 'stopped' | 'running' | 'paused';
  uptime_seconds: number;
  last_error: string | null;
}

export interface WSMessage {
  type: 'portfolio' | 'trades' | 'running_trade' | 'status' | 'error' | 'ping';
  data: any;
}
