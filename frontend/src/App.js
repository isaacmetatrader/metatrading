import React, { useState, useEffect, useCallback } from 'react';
import './App.css';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Trading Dashboard Component
const TradingDashboard = () => {
  const [accountInfo, setAccountInfo] = useState(null);
  const [marketData, setMarketData] = useState({});
  const [indicators, setIndicators] = useState({});
  const [signals, setSignals] = useState({});
  const [positions, setPositions] = useState([]);
  const [riskMetrics, setRiskMetrics] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [lastUpdate, setLastUpdate] = useState(null);

  const TRADING_PAIRS = ['USDJPY', 'EURUSD', 'GBPUSD'];

  // Fetch all market data for all pairs
  const fetchMarketData = useCallback(async () => {
    try {
      const promises = TRADING_PAIRS.map(async (symbol) => {
        const [marketResponse, indicatorResponse, signalResponse] = await Promise.all([
          axios.get(`${API}/market/${symbol}`),
          axios.get(`${API}/indicators/${symbol}`),
          axios.get(`${API}/signal/${symbol}`)
        ]);
        
        return {
          symbol,
          market: marketResponse.data,
          indicator: indicatorResponse.data,
          signal: signalResponse.data
        };
      });
      
      const results = await Promise.all(promises);
      
      const newMarketData = {};
      const newIndicators = {};
      const newSignals = {};
      
      results.forEach(({ symbol, market, indicator, signal }) => {
        newMarketData[symbol] = market;
        newIndicators[symbol] = indicator;
        newSignals[symbol] = signal;
      });
      
      setMarketData(newMarketData);
      setIndicators(newIndicators);
      setSignals(newSignals);
      setLastUpdate(new Date());
      
    } catch (error) {
      console.error('Error fetching market data:', error);
    }
  }, []);

  // Fetch positions and risk metrics
  const fetchPositionsAndRisk = useCallback(async () => {
    try {
      const [positionsResponse, riskResponse] = await Promise.all([
        axios.get(`${API}/positions`),
        axios.get(`${API}/risk`)
      ]);
      
      setPositions(positionsResponse.data);
      setRiskMetrics(riskResponse.data);
    } catch (error) {
      console.error('Error fetching positions/risk:', error);
    }
  }, []);

  // Connect to MT5
  const connectMT5 = async () => {
    try {
      setIsLoading(true);
      const response = await axios.post(`${API}/connect`);
      setIsConnected(response.data.connected);
      if (response.data.connected) {
        await fetchAccountInfo();
        await fetchMarketData();
        await fetchPositionsAndRisk();
      }
    } catch (error) {
      console.error('Error connecting to MT5:', error);
    } finally {
      setIsLoading(false);
    }
  };

  // Fetch account information
  const fetchAccountInfo = async () => {
    try {
      const response = await axios.get(`${API}/account`);
      setAccountInfo(response.data);
    } catch (error) {
      console.error('Error fetching account info:', error);
    }
  };

  // Execute manual trade
  const executeTrade = async (symbol) => {
    try {
      const response = await axios.post(`${API}/trade/${symbol}`);
      if (response.data.success) {
        console.log('Trade executed successfully');
        await fetchAccountInfo();
        await fetchPositionsAndRisk();
      } else {
        alert(response.data.message);
      }
    } catch (error) {
      console.error('Error executing trade:', error);
      alert('Error executing trade. Check console for details.');
    }
  };

  // Close position
  const closePosition = async (positionId) => {
    try {
      const response = await axios.post(`${API}/close/${positionId}`);
      if (response.data.success) {
        console.log('Position closed successfully');
        await fetchAccountInfo();
        await fetchPositionsAndRisk();
      }
    } catch (error) {
      console.error('Error closing position:', error);
    }
  };

  // Initialize dashboard
  useEffect(() => {
    connectMT5();
  }, []);

  // Set up periodic updates
  useEffect(() => {
    if (isConnected) {
      const interval = setInterval(() => {
        fetchMarketData();
        fetchPositionsAndRisk();
      }, 5000); // Update every 5 seconds
      
      return () => clearInterval(interval);
    }
  }, [isConnected, fetchMarketData, fetchPositionsAndRisk]);

  const formatCurrency = (value) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(value);
  };

  const formatPercentage = (value) => {
    return `${value >= 0 ? '+' : ''}${value.toFixed(2)}%`;
  };

  const getSignalColor = (signal) => {
    switch(signal) {
      case 'BUY': return 'bg-green-600';
      case 'SELL': return 'bg-red-600';
      default: return 'bg-gray-600';
    }
  };

  const getRSIColor = (rsi) => {
    if (rsi < 30) return 'text-green-400';
    if (rsi > 70) return 'text-red-400';
    return 'text-yellow-400';
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-900 text-white flex items-center justify-center">
        <div className="text-center">
          <div className="loading-spinner mx-auto mb-4"></div>
          <p className="text-xl">Initializing Trading Robot...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-900 text-white p-6">
      <div className="max-w-7xl mx-auto">
        
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-center mb-4">
            🤖 Intraday Trading Robot
          </h1>
          <div className="flex justify-center items-center space-x-4">
            <div className={`px-4 py-2 rounded-lg ${isConnected ? 'bg-green-600' : 'bg-red-600'}`}>
              {isConnected ? '🟢 Connected to MT5' : '🔴 Disconnected'}
            </div>
            {lastUpdate && (
              <div className="px-4 py-2 rounded-lg bg-blue-600">
                📡 Last Update: {lastUpdate.toLocaleTimeString()}
              </div>
            )}
          </div>
        </div>

        {/* Account Overview */}
        {accountInfo && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
            <div className="bg-gray-800 p-6 rounded-lg">
              <h3 className="text-lg font-semibold mb-2">Balance</h3>
              <p className="text-2xl font-bold text-green-400">
                {formatCurrency(accountInfo.balance)}
              </p>
            </div>
            <div className="bg-gray-800 p-6 rounded-lg">
              <h3 className="text-lg font-semibold mb-2">Equity</h3>
              <p className="text-2xl font-bold text-blue-400">
                {formatCurrency(accountInfo.equity)}
              </p>
            </div>
            <div className="bg-gray-800 p-6 rounded-lg">
              <h3 className="text-lg font-semibold mb-2">Profit</h3>
              <p className={`text-2xl font-bold ${accountInfo.profit >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                {formatCurrency(accountInfo.profit)}
              </p>
            </div>
            <div className="bg-gray-800 p-6 rounded-lg">
              <h3 className="text-lg font-semibold mb-2">Free Margin</h3>
              <p className="text-2xl font-bold text-yellow-400">
                {formatCurrency(accountInfo.free_margin)}
              </p>
            </div>
          </div>
        )}

        {/* Risk Management */}
        {riskMetrics && (
          <div className="bg-gray-800 p-6 rounded-lg mb-8">
            <h3 className="text-xl font-semibold mb-4">Risk Management</h3>
            <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
              <div>
                <p className="text-sm text-gray-400">Daily P&L</p>
                <p className={`text-lg font-bold ${riskMetrics.daily_pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                  {formatCurrency(riskMetrics.daily_pnl)}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-400">Daily P&L %</p>
                <p className={`text-lg font-bold ${riskMetrics.daily_pnl_percentage >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                  {formatPercentage(riskMetrics.daily_pnl_percentage)}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-400">Positions</p>
                <p className="text-lg font-bold text-blue-400">
                  {riskMetrics.total_positions}/3
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-400">Risk per Trade</p>
                <p className="text-lg font-bold text-yellow-400">
                  {riskMetrics.risk_per_trade.toFixed(1)}%
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-400">Trading Status</p>
                <p className={`text-lg font-bold ${riskMetrics.can_trade ? 'text-green-400' : 'text-red-400'}`}>
                  {riskMetrics.can_trade ? '✅ Can Trade' : '❌ Blocked'}
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Market Overview */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
          {TRADING_PAIRS.map(symbol => {
            const market = marketData[symbol];
            const indicator = indicators[symbol];
            const signal = signals[symbol];
            
            return (
              <div key={symbol} className="bg-gray-800 p-6 rounded-lg trading-card">
                <div className="flex justify-between items-center mb-4">
                  <h3 className="text-xl font-semibold">{symbol}</h3>
                  {signal && (
                    <div className={`px-3 py-1 rounded-full text-sm font-bold ${getSignalColor(signal.signal)}`}>
                      {signal.signal} ({(signal.strength * 100).toFixed(0)}%)
                    </div>
                  )}
                </div>
                
                {market && (
                  <div className="space-y-2 mb-4">
                    <div className="flex justify-between">
                      <span className="text-gray-400">Bid:</span>
                      <span className="font-mono text-green-400">{market.bid.toFixed(symbol === 'USDJPY' ? 2 : 4)}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-400">Ask:</span>
                      <span className="font-mono text-red-400">{market.ask.toFixed(symbol === 'USDJPY' ? 2 : 4)}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-400">Spread:</span>
                      <span className="font-mono text-yellow-400">{(market.spread * 10000).toFixed(1)} pips</span>
                    </div>
                  </div>
                )}
                
                {indicator && (
                  <div className="space-y-2 mb-4">
                    <div className="flex justify-between">
                      <span className="text-gray-400">RSI:</span>
                      <span className={`font-mono ${getRSIColor(indicator.rsi)}`}>
                        {indicator.rsi.toFixed(1)}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-400">MACD:</span>
                      <span className={`font-mono ${indicator.macd_histogram > 0 ? 'text-green-400' : 'text-red-400'}`}>
                        {indicator.macd_histogram.toFixed(4)}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-400">Chaikin:</span>
                      <span className={`font-mono ${indicator.chaikin_oscillator > 0 ? 'text-green-400' : 'text-red-400'}`}>
                        {indicator.chaikin_oscillator.toFixed(4)}
                      </span>
                    </div>
                  </div>
                )}
                
                <button
                  onClick={() => executeTrade(symbol)}
                  disabled={!riskMetrics?.can_trade}
                  className={`w-full py-2 px-4 rounded-lg font-semibold transition-all ${
                    riskMetrics?.can_trade 
                      ? 'bg-blue-600 hover:bg-blue-700 text-white hover:transform hover:scale-105' 
                      : 'bg-gray-600 text-gray-400 cursor-not-allowed'
                  }`}
                >
                  Execute Trade
                </button>
              </div>
            );
          })}
        </div>

        {/* Open Positions */}
        {positions.length > 0 && (
          <div className="bg-gray-800 p-6 rounded-lg mb-8">
            <h3 className="text-xl font-semibold mb-4">Open Positions</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-gray-700">
                    <th className="text-left py-2">Symbol</th>
                    <th className="text-left py-2">Type</th>
                    <th className="text-left py-2">Volume</th>
                    <th className="text-left py-2">Open Price</th>
                    <th className="text-left py-2">Current Price</th>
                    <th className="text-left py-2">Profit</th>
                    <th className="text-left py-2">SL/TP</th>
                    <th className="text-left py-2">Action</th>
                  </tr>
                </thead>
                <tbody>
                  {positions.map((position) => (
                    <tr key={position.id} className="border-b border-gray-700">
                      <td className="py-3 font-semibold">{position.symbol}</td>
                      <td className={`py-3 ${position.type === 'BUY' ? 'text-green-400' : 'text-red-400'}`}>
                        {position.type}
                      </td>
                      <td className="py-3">{position.volume}</td>
                      <td className="py-3 font-mono">
                        {position.open_price.toFixed(position.symbol === 'USDJPY' ? 2 : 4)}
                      </td>
                      <td className="py-3 font-mono">
                        {position.current_price.toFixed(position.symbol === 'USDJPY' ? 2 : 4)}
                      </td>
                      <td className={`py-3 font-semibold ${position.profit >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                        {formatCurrency(position.profit)}
                      </td>
                      <td className="py-3 text-xs">
                        <div>SL: {position.stop_loss?.toFixed(position.symbol === 'USDJPY' ? 2 : 4)}</div>
                        <div>TP: {position.take_profit?.toFixed(position.symbol === 'USDJPY' ? 2 : 4)}</div>
                      </td>
                      <td className="py-3">
                        <button
                          onClick={() => closePosition(position.id)}
                          className="bg-red-600 hover:bg-red-700 px-3 py-1 rounded text-xs transition-all hover:transform hover:scale-105"
                        >
                          Close
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* Trading Strategy Info */}
        <div className="bg-gray-800 p-6 rounded-lg">
          <h3 className="text-xl font-semibold mb-4">Trading Strategy</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h4 className="font-semibold mb-2">Strategy: RSI + MACD + Chaikin</h4>
              <ul className="text-sm text-gray-300 space-y-1">
                <li>🎯 <strong>Buy Signal:</strong> RSI &lt; 30 + MACD Bullish + Chaikin Positive</li>
                <li>🎯 <strong>Sell Signal:</strong> RSI &gt; 70 + MACD Bearish + Chaikin Negative</li>
                <li>📊 <strong>Signal Strength:</strong> Based on indicator confluence</li>
                <li>⏰ <strong>Timeframe:</strong> 5-minute charts for intraday trading</li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-2">Risk Management</h4>
              <ul className="text-sm text-gray-300 space-y-1">
                <li>💰 <strong>Risk per Trade:</strong> 5% of account equity</li>
                <li>📉 <strong>Daily Loss Limit:</strong> 5% of account balance</li>
                <li>🎲 <strong>Max Positions:</strong> 3 simultaneous trades</li>
                <li>🛡️ <strong>Stop Loss:</strong> 20 pips | <strong>Take Profit:</strong> 40 pips</li>
              </ul>
            </div>
          </div>
        </div>

        {/* Market Status */}
        <div className="mt-8 text-center text-gray-400">
          <p>🏦 Markets are currently closed (Sunday). Perfect time for testing! 🧪</p>
          <p className="text-xs mt-2">
            Trading will resume when markets open. All signals and positions are simulated for testing.
          </p>
        </div>
      </div>
    </div>
  );
};

function App() {
  return (
    <div className="App">
      <TradingDashboard />
    </div>
  );
}

export default App;