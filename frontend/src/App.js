import React, { useState, useEffect, useCallback } from 'react';
import './App.css';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Advanced Trading Dashboard Component
const AdvancedTradingDashboard = () => {
  const [accountInfo, setAccountInfo] = useState(null);
  const [marketData, setMarketData] = useState({});
  const [indicators, setIndicators] = useState({});
  const [marketConditions, setMarketConditions] = useState({});
  const [signals, setSignals] = useState({});
  const [positions, setPositions] = useState([]);
  const [riskMetrics, setRiskMetrics] = useState(null);
  const [performance, setPerformance] = useState(null);
  const [tradingStatus, setTradingStatus] = useState(null);
  const [fundamentalAnalysis, setFundamentalAnalysis] = useState({});
  const [economicCalendar, setEconomicCalendar] = useState([]);
  const [marketNews, setMarketNews] = useState([]);
  const [centralBanks, setCentralBanks] = useState([]);
  const [robotConfig, setRobotConfig] = useState(null);
  const [configPresets, setConfigPresets] = useState(null);
  const [showConfigPanel, setShowConfigPanel] = useState(false);
  const [isConnected, setIsConnected] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [lastUpdate, setLastUpdate] = useState(null);
  const [autoTradingStatus, setAutoTradingStatus] = useState(null);
  const [autoTradingHistory, setAutoTradingHistory] = useState([]);
  const [currentEvaluations, setCurrentEvaluations] = useState({});
  const [leverageSettings, setLeverageSettings] = useState(null);
  const [currentLeverages, setCurrentLeverages] = useState({});
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [loginCredentials, setLoginCredentials] = useState({
    account: '',
    password: '',
    server: 'Demo'
  });
  const [availableServers] = useState([
    'Demo', 'MetaQuotes-Demo', 'Exness-Demo', 'XM-Demo', 'FXTM-Demo', 
    'IC Markets-Demo', 'Pepperstone-Demo', 'OANDA-Demo', 'Live-Server-1', 'Custom'
  ]);
  
  // Connection monitoring and audio alerts
  const [connectionStrength, setConnectionStrength] = useState('good'); // 'good', 'weak', 'poor', 'disconnected'
  const [audioAlertActive, setAudioAlertActive] = useState(false);
  const [lastConnectionCheck, setLastConnectionCheck] = useState(null);
  const [hasOpenPositions, setHasOpenPositions] = useState(false);
  const [disconnectedWithPositions, setDisconnectedWithPositions] = useState(false);
  const [audioContext, setAudioContext] = useState(null);
  
  // PWA Installation
  const [showInstallPrompt, setShowInstallPrompt] = useState(false);
  const [isStandalone, setIsStandalone] = useState(false);

  // Extended Trading Pairs including Major Forex and Commodities
  const TRADING_PAIRS = [
    // Major Forex Pairs
    "EURUSD", "GBPUSD", "USDJPY", "USDCHF",
    // Other Popular Pairs  
    "AUDUSD", "USDCAD", "NZDUSD",
    // Cross Pairs
    "EURJPY", "GBPJPY", "EURGBP",
    // Commodities
    "XAUUSD",  // Gold
    "XAGUSD",  // Silver
    "USOIL",   // WTI Oil
    "UKOIL"    // Brent Oil
  ];

  // Fetch enhanced data including fundamental analysis
  const fetchEnhancedData = useCallback(async () => {
    try {
      const promises = TRADING_PAIRS.map(async (symbol) => {
        const [marketResponse, indicatorResponse, conditionsResponse, signalResponse, fundamentalResponse] = await Promise.all([
          axios.get(`${API}/market/${symbol}`),
          axios.get(`${API}/indicators/${symbol}`),
          axios.get(`${API}/market-conditions/${symbol}`),
          axios.get(`${API}/signal/${symbol}`),
          axios.get(`${API}/fundamental-analysis/${symbol}`)
        ]);
        
        return {
          symbol,
          market: marketResponse.data,
          indicator: indicatorResponse.data,
          conditions: conditionsResponse.data,
          signal: signalResponse.data,
          fundamental: fundamentalResponse.data
        };
      });
      
      const results = await Promise.all(promises);
      
      const newMarketData = {};
      const newIndicators = {};
      const newConditions = {};
      const newSignals = {};
      const newFundamental = {};
      
      results.forEach(({ symbol, market, indicator, conditions, signal, fundamental }) => {
        newMarketData[symbol] = market;
        newIndicators[symbol] = indicator;
        newConditions[symbol] = conditions;
        newSignals[symbol] = signal;
        newFundamental[symbol] = fundamental;
      });
      
      setMarketData(newMarketData);
      setIndicators(newIndicators);
      setMarketConditions(newConditions);
      setSignals(newSignals);
      setFundamentalAnalysis(newFundamental);
      setLastUpdate(new Date());
      
    } catch (error) {
      console.error('Error fetching enhanced data:', error);
    }
  }, []);

  // Fetch robot configuration
  const fetchRobotConfig = useCallback(async () => {
    try {
      const [configResponse, presetsResponse] = await Promise.all([
        axios.get(`${API}/config`),
        axios.get(`${API}/config/presets`)
      ]);
      
      setRobotConfig(configResponse.data);
      setConfigPresets(presetsResponse.data);
    } catch (error) {
      console.error('Error fetching robot config:', error);
    }
  }, []);

  // Update robot configuration
  const updateRobotConfig = async (configUpdates) => {
    try {
      const response = await axios.post(`${API}/config`, configUpdates);
      if (response.data.success) {
        setRobotConfig(response.data);
        console.log('Configuration updated:', response.data.message);
      }
    } catch (error) {
      console.error('Error updating configuration:', error);
    }
  };

  // Apply configuration preset
  const applyConfigPreset = async (presetName) => {
    try {
      const response = await axios.post(`${API}/config/preset/${presetName}`);
      if (response.data.success) {
        setRobotConfig(response.data);
        console.log('Preset applied:', response.data.message);
      }
    } catch (error) {
      console.error('Error applying preset:', error);
    }
  };

  // Auto-trading control functions
  const startAutoTrading = async () => {
    try {
      const response = await axios.post(`${API}/auto-trading/start`);
      if (response.data.success) {
        console.log('Auto-trading started:', response.data.message);
        await fetchAutoTradingStatus();
      } else {
        alert(`Failed to start auto-trading: ${response.data.message}`);
      }
    } catch (error) {
      console.error('Error starting auto-trading:', error);
      alert('Error starting auto-trading. Check console for details.');
    }
  };

  const stopAutoTrading = async () => {
    try {
      const response = await axios.post(`${API}/auto-trading/stop`);
      if (response.data.success) {
        console.log('Auto-trading stopped:', response.data.message);
        await fetchAutoTradingStatus();
      } else {
        alert(`Failed to stop auto-trading: ${response.data.message}`);
      }
    } catch (error) {
      console.error('Error stopping auto-trading:', error);
      alert('Error stopping auto-trading. Check console for details.');
    }
  };

  const fetchAutoTradingStatus = async () => {
    try {
      const response = await axios.get(`${API}/auto-trading/status`);
      setAutoTradingStatus(response.data.status);
      setAutoTradingHistory(response.data.history || []);
    } catch (error) {
      console.error('Error fetching auto-trading status:', error);
    }
  };

  const fetchCurrentEvaluations = async () => {
    try {
      const response = await axios.get(`${API}/auto-trading/evaluations`);
      setCurrentEvaluations(response.data.evaluations || {});
    } catch (error) {
      console.error('Error fetching current evaluations:', error);
    }
  };

  // Leverage management functions
  const fetchLeverageSettings = async () => {
    try {
      const response = await axios.get(`${API}/leverage/settings`);
      setLeverageSettings(response.data);
    } catch (error) {
      console.error('Error fetching leverage settings:', error);
    }
  };

  const updateLeverageSettings = async (settings) => {
    try {
      const response = await axios.post(`${API}/leverage/settings`, settings);
      if (response.data.success) {
        setLeverageSettings(response.data.settings);
        console.log('Leverage settings updated:', response.data.message);
      } else {
        alert(`Failed to update leverage settings: ${response.data.message}`);
      }
    } catch (error) {
      console.error('Error updating leverage settings:', error);
      alert('Error updating leverage settings. Check console for details.');
    }
  };

  const fetchCurrentLeverages = async () => {
    try {
      const leveragePromises = TRADING_PAIRS.map(async (symbol) => {
        const response = await axios.get(`${API}/leverage/current/${symbol}`);
        return { symbol, data: response.data };
      });
      
      const results = await Promise.all(leveragePromises);
      const newLeverages = {};
      
      results.forEach(({ symbol, data }) => {
        newLeverages[symbol] = data;
      });
      
      setCurrentLeverages(newLeverages);
    } catch (error) {
      console.error('Error fetching current leverages:', error);
    }
  };

  // Authentication functions
  const handleLogin = async () => {
    if (!loginCredentials.account || !loginCredentials.password) {
      alert('Please enter both account and password');
      return;
    }

    try {
      // Store credentials in localStorage for session persistence
      localStorage.setItem('tradingRobotCredentials', JSON.stringify({
        account: loginCredentials.account,
        server: loginCredentials.server,
        loginTime: new Date().toISOString()
      }));

      // Set logged in state
      setIsLoggedIn(true);
      
      // Initialize the trading system by calling the connect logic directly
      setIsLoading(true);
      try {
        await fetchEnhancedData();
        await fetchSystemStatus();
        await fetchEconomicIntelligence();
        await fetchRobotConfig();
        await fetchAutoTradingStatus();
        await fetchLeverageSettings();
        setIsConnected(true);
      } catch (error) {
        console.error('Error initializing system after login:', error);
      } finally {
        setIsLoading(false);
      }
      
      console.log(`✅ Logged in successfully with account: ${loginCredentials.account} on ${loginCredentials.server}`);
    } catch (error) {
      console.error('Login failed:', error);
      alert('Login failed. Please check your credentials and try again.');
    }
  };

  const handleLogout = () => {
    // Clear credentials from localStorage
    localStorage.removeItem('tradingRobotCredentials');
    
    // Reset all state
    setIsLoggedIn(false);
    setIsConnected(false);
    setMarketData({});
    setAccountInfo({});
    setPositions([]);
    setSignals([]);
    setEconomicCalendar([]);
    setMarketNews([]);
    setCentralBanks([]);
    setFundamentalAnalysis({});
    setRobotConfig(null);
    setAutoTradingStatus(null);
    setLeverageSettings(null);
    
    // Reset login form
    setLoginCredentials({
      account: '',
      password: '',
      server: 'Demo'
    });
    
    console.log('🚪 Logged out successfully');
  };

  const checkExistingSession = () => {
    const savedCredentials = localStorage.getItem('tradingRobotCredentials');
    if (savedCredentials) {
      try {
        const credentials = JSON.parse(savedCredentials);
        const loginTime = new Date(credentials.loginTime);
        const now = new Date();
        const hoursSinceLogin = (now - loginTime) / (1000 * 60 * 60);
        
        // Auto-logout after 24 hours
        if (hoursSinceLogin < 24) {
          setLoginCredentials({
            account: credentials.account,
            password: '********', // Don't store actual password
            server: credentials.server
          });
          setIsLoggedIn(true);
          
          // Auto-initialize system for existing session
          setTimeout(async () => {
            setIsLoading(true);
            try {
              await fetchEnhancedData();
              await fetchSystemStatus();
              await fetchEconomicIntelligence();
              await fetchRobotConfig();
              await fetchAutoTradingStatus();
              await fetchLeverageSettings();
              setIsConnected(true);
            } catch (error) {
              console.error('Error auto-connecting existing session:', error);
            } finally {
              setIsLoading(false);
            }
          }, 1000);
          
          return true;
        } else {
          // Session expired, clear it
          localStorage.removeItem('tradingRobotCredentials');
        }
      } catch (error) {
        console.error('Error parsing saved credentials:', error);
        localStorage.removeItem('tradingRobotCredentials');
      }
    }
    return false;
  };

  // Audio Alert System for Connection Issues and Open Positions
  const initializeAudioContext = () => {
    if (!audioContext) {
      const context = new (window.AudioContext || window.webkitAudioContext)();
      setAudioContext(context);
      return context;
    }
    return audioContext;
  };

  const playAlertBeep = (type = 'warning', duration = 500, frequency = 800) => {
    try {
      const context = initializeAudioContext();
      if (context.state === 'suspended') {
        context.resume();
      }
      
      const oscillator = context.createOscillator();
      const gainNode = context.createGain();
      
      oscillator.connect(gainNode);
      gainNode.connect(context.destination);
      
      // Different beep patterns for different alerts
      if (type === 'critical') {
        // Rapid beeping for critical issues (disconnection with open positions)
        frequency = 1000;
        duration = 300;
        gainNode.gain.setValueAtTime(0.3, context.currentTime);
        gainNode.gain.exponentialRampToValueAtTime(0.01, context.currentTime + duration / 1000);
      } else if (type === 'warning') {
        // Slower beeping for warnings (poor connection)
        frequency = 600;
        duration = 800;
        gainNode.gain.setValueAtTime(0.2, context.currentTime);
        gainNode.gain.exponentialRampToValueAtTime(0.01, context.currentTime + duration / 1000);
      }
      
      oscillator.frequency.setValueAtTime(frequency, context.currentTime);
      oscillator.type = 'triangle';
      oscillator.start(context.currentTime);
      oscillator.stop(context.currentTime + duration / 1000);
      
    } catch (error) {
      console.error('Error playing audio alert:', error);
    }
  };

  const startCriticalAlert = () => {
    if (audioAlertActive) return;
    
    setAudioAlertActive(true);
    
    const criticalAlertInterval = setInterval(() => {
      if (disconnectedWithPositions && hasOpenPositions) {
        playAlertBeep('critical');
        // Play three rapid beeps
        setTimeout(() => playAlertBeep('critical'), 400);
        setTimeout(() => playAlertBeep('critical'), 800);
      } else {
        clearInterval(criticalAlertInterval);
        setAudioAlertActive(false);
      }
    }, 2000); // Beep every 2 seconds until user attention
  };

  const stopCriticalAlert = () => {
    setAudioAlertActive(false);
    setDisconnectedWithPositions(false);
  };

  const checkConnectionStrength = async () => {
    try {
      const startTime = Date.now();
      const response = await axios.get(`${API}/account`, { timeout: 5000 });
      const endTime = Date.now();
      const responseTime = endTime - startTime;
      
      let strength = 'good';
      
      if (responseTime > 3000) {
        strength = 'poor';
        // Play warning beep for poor connection
        playAlertBeep('warning');
      } else if (responseTime > 1500) {
        strength = 'weak';
      }
      
      setConnectionStrength(strength);
      setLastConnectionCheck(new Date());
      
      // Check if disconnected while having open positions
      if (response && response.status === 200) {
        // Connection is OK, stop any critical alerts
        if (disconnectedWithPositions) {
          stopCriticalAlert();
        }
      }
      
      return true;
    } catch (error) {
      console.error('Connection check failed:', error);
      setConnectionStrength('disconnected');
      
      // Critical: Check if we have open positions while disconnected
      if (positions.length > 0) {
        setDisconnectedWithPositions(true);
        setHasOpenPositions(true);
        startCriticalAlert(); // Start critical beeping
      }
      
      return false;
    }
  };

  const dismissAlert = () => {
    stopCriticalAlert();
    // User has acknowledged the alert
    console.log('🔕 Alert dismissed by user');
  };

  // Fetch economic intelligence data
  const fetchEconomicIntelligence = useCallback(async () => {
    try {
      const [calendarResponse, newsResponse, banksResponse] = await Promise.all([
        axios.get(`${API}/economic-calendar`),
        axios.get(`${API}/market-news`),
        axios.get(`${API}/central-banks`)
      ]);
      
      setEconomicCalendar(calendarResponse.data.events || []);
      setMarketNews(newsResponse.data.news || []);
      setCentralBanks(banksResponse.data.central_banks || []);
    } catch (error) {
      console.error('Error fetching economic intelligence:', error);
    }
  }, []);

  // Fetch system status and metrics
  const fetchSystemStatus = useCallback(async () => {
    try {
      const [positionsResponse, riskResponse, performanceResponse, statusResponse] = await Promise.all([
        axios.get(`${API}/positions`),
        axios.get(`${API}/risk`),
        axios.get(`${API}/performance`),
        axios.get(`${API}/trading-status`)
      ]);
      
      setPositions(positionsResponse.data);
      setRiskMetrics(riskResponse.data);
      setPerformance(performanceResponse.data);
      setTradingStatus(statusResponse.data);
    } catch (error) {
      console.error('Error fetching system status:', error);
    }
  }, []);

  // Connect to advanced MT5 system
  const connectAdvancedMT5 = async () => {
    try {
      setIsLoading(true);
      const response = await axios.post(`${API}/connect`);
      setIsConnected(response.data.connected);
      if (response.data.connected) {
        await fetchAccountInfo();
        await fetchEnhancedData();
        await fetchSystemStatus();
        await fetchEconomicIntelligence();
        await fetchRobotConfig();
        await fetchAutoTradingStatus();
        await fetchLeverageSettings();
      }
    } catch (error) {
      console.error('Error connecting to Advanced MT5:', error);
    } finally {
      setIsLoading(false);
    }
  };

  // Fetch enhanced account information
  const fetchAccountInfo = async () => {
    try {
      const response = await axios.get(`${API}/account`);
      setAccountInfo(response.data);
    } catch (error) {
      console.error('Error fetching account info:', error);
    }
  };

  // Execute enhanced trade
  const executeAdvancedTrade = async (symbol) => {
    try {
      const response = await axios.post(`${API}/trade/${symbol}?force=true`);
      if (response.data.success) {
        console.log('Advanced trade executed successfully:', response.data.signal_analysis);
        await fetchAccountInfo();
        await fetchSystemStatus();
      } else {
        alert(`Trade blocked: ${response.data.message}`);
        if (response.data.signal_details) {
          console.log('Signal details:', response.data.signal_details);
        }
      }
    } catch (error) {
      console.error('Error executing advanced trade:', error);
      alert('Error executing trade. Check console for details.');
    }
  };

  // Close enhanced position
  const closeEnhancedPosition = async (positionId) => {
    try {
      const response = await axios.post(`${API}/close/${positionId}`);
      if (response.data.success) {
        console.log('Position closed successfully. Final profit:', response.data.final_profit);
        await fetchAccountInfo();
        await fetchSystemStatus();
      }
    } catch (error) {
      console.error('Error closing position:', error);
    }
  };

  // Check for existing session on component mount
  useEffect(() => {
    checkExistingSession();
    
    // Check if PWA is already installed (standalone mode)
    setIsStandalone(window.navigator.standalone || window.matchMedia('(display-mode: standalone)').matches);
    
    // Listen for PWA install prompt
    const handleInstallPrompt = () => {
      if (!isStandalone) {
        setShowInstallPrompt(true);
      }
    };
    
    window.addEventListener('pwaInstallAvailable', handleInstallPrompt);
    
    return () => {
      window.removeEventListener('pwaInstallAvailable', handleInstallPrompt);
    };
  }, []);

  // PWA Installation handler
  const handleInstallPWA = () => {
    if (window.installPWA) {
      window.installPWA();
      setShowInstallPrompt(false);
    }
  };

  const dismissInstallPrompt = () => {
    setShowInstallPrompt(false);
  };

  // Initialize dashboard
  useEffect(() => {
    connectAdvancedMT5();
  }, []);

  // Set up periodic updates
  useEffect(() => {
    if (isConnected) {
      const interval = setInterval(() => {
        fetchEnhancedData();
        fetchSystemStatus();
        fetchAutoTradingStatus();
        
        // Enhanced connection monitoring
        checkConnectionStrength();
        
        // Update economic intelligence and leverages less frequently (every 30 seconds)
        if (Date.now() % 30000 < 5000) {
          fetchEconomicIntelligence();
          fetchCurrentEvaluations();
          fetchCurrentLeverages();
        }
      }, 5000); // Update every 5 seconds
      
      return () => clearInterval(interval);
    }
  }, [isConnected, fetchEnhancedData, fetchSystemStatus]);

  // Utility functions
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

  const getConditionColor = (condition) => {
    switch(condition) {
      case 'EXCELLENT': return 'text-green-400';
      case 'GOOD': return 'text-blue-400';
      case 'MODERATE': return 'text-yellow-400';
      case 'POOR': return 'text-red-400';
      default: return 'text-gray-400';
    }
  };

  const getTrendColor = (trend) => {
    switch(trend) {
      case 'BULLISH': return 'text-green-400';
      case 'BEARISH': return 'text-red-400';
      case 'SIDEWAYS': return 'text-yellow-400';
      default: return 'text-gray-400';
    }
  };

  const getRiskColor = (score) => {
    if (score <= 3) return 'text-green-400';
    if (score <= 6) return 'text-yellow-400';
    return 'text-red-400';
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-900 text-white flex items-center justify-center">
        <div className="text-center">
          <div className="loading-spinner mx-auto mb-4"></div>
          <p className="text-xl">Initializing Advanced Trading Robot v2.0...</p>
          <p className="text-sm text-gray-400 mt-2">Loading EMA filters, ATR analysis, and market conditions...</p>
        </div>
      </div>
    );
  }

  // Show login screen if not logged in
  if (!isLoggedIn) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-900 via-blue-900 to-purple-900 flex items-center justify-center p-4">
        <div className="bg-gray-800 rounded-2xl shadow-2xl border border-gray-700 p-8 w-full max-w-md">
          <div className="text-center mb-8">
            <h1 className="text-3xl font-bold text-white mb-2">🤖 Trading Robot v2.0</h1>
            <p className="text-gray-400">Advanced Intraday Trading System</p>
            <div className="mt-4 text-sm text-blue-400">
              ⚡ Ultra-High Leverage • 🎯 AI-Powered Signals • 📊 Real-time Analysis
            </div>
          </div>

          <div className="space-y-6">
            {/* Account Input */}
            <div>
              <label className="block text-sm font-semibold text-gray-300 mb-2">
                💼 Trading Account
              </label>
              <input
                type="text"
                value={loginCredentials.account}
                onChange={(e) => setLoginCredentials({...loginCredentials, account: e.target.value})}
                placeholder="Enter your trading account number"
                className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>

            {/* Password Input */}
            <div>
              <label className="block text-sm font-semibold text-gray-300 mb-2">
                🔐 Password
              </label>
              <input
                type="password"
                value={loginCredentials.password}
                onChange={(e) => setLoginCredentials({...loginCredentials, password: e.target.value})}
                placeholder="Enter your password"
                className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              />
            </div>

            {/* Server Selection */}
            <div>
              <label className="block text-sm font-semibold text-gray-300 mb-2">
                🌐 Trading Server
              </label>
              <select
                value={loginCredentials.server}
                onChange={(e) => setLoginCredentials({...loginCredentials, server: e.target.value})}
                className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
              >
                {availableServers.map((server) => (
                  <option key={server} value={server}>{server}</option>
                ))}
              </select>
            </div>

            {/* Login Button */}
            <button
              onClick={handleLogin}
              disabled={!loginCredentials.account || !loginCredentials.password}
              className={`w-full py-4 px-6 rounded-lg font-bold text-lg transition-all duration-200 ${
                loginCredentials.account && loginCredentials.password
                  ? 'bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-700 hover:to-purple-700 text-white shadow-lg hover:shadow-xl transform hover:scale-105'
                  : 'bg-gray-600 text-gray-400 cursor-not-allowed'
              }`}
            >
              {isLoading ? (
                <div className="flex items-center justify-center">
                  <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-white mr-3"></div>
                  Connecting...
                </div>
              ) : (
                '🚀 Launch Trading Robot'
              )}
            </button>

            {/* Demo Account Info */}
            <div className="bg-blue-900 bg-opacity-30 border border-blue-700 rounded-lg p-4 mt-6">
              <div className="flex items-center mb-2">
                <div className="text-blue-400 text-sm font-semibold">💡 Demo Account Info</div>
              </div>
              <div className="text-xs text-gray-300 space-y-1">
                <div>• Account: <span className="text-blue-400 font-mono">67019803</span></div>
                <div>• Password: <span className="text-blue-400 font-mono">bLb9EnNU</span></div>
                <div>• Server: <span className="text-blue-400">Demo</span></div>
              </div>
            </div>

            {/* Features Preview */}
            <div className="bg-gray-700 bg-opacity-50 rounded-lg p-4 mt-4">
              <div className="text-xs text-gray-400 text-center">
                <div className="flex justify-center space-x-4 mb-2">
                  <span>🎯 RSI+MACD+Chaikin</span>
                  <span>⚡ Up to 400x Leverage</span>
                </div>
                <div className="flex justify-center space-x-4">
                  <span>🛡️ Advanced Risk Mgmt</span>
                  <span>📈 Auto-Trading</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Loading screen
  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-gray-900 via-blue-900 to-purple-900 flex items-center justify-center">
        <div className="text-center text-white">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-400 mx-auto mb-4"></div>
          <h2 className="text-2xl font-bold mb-2">🤖 Initializing Trading Robot</h2>
          <p className="text-gray-400">Connecting to trading systems...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-900 text-white p-6">
      <div className="max-w-7xl mx-auto">
        
        {/* Enhanced Header with Configuration Control */}
        <div className="mb-8">
          <div className="flex justify-between items-center mb-4">
            <div>
              <h1 className="text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-blue-400 to-purple-500">
                Advanced Intraday Trading Robot v2.0
              </h1>
              <div className="flex items-center mt-2 space-x-4 text-sm">
                <div className="flex items-center text-gray-400">
                  <div className="w-2 h-2 bg-green-500 rounded-full mr-2"></div>
                  Account: <span className="text-blue-400 ml-1 font-mono">{loginCredentials.account}</span>
                </div>
                <div className="text-gray-400">•</div>
                <div className="text-gray-400">
                  Server: <span className="text-green-400">{loginCredentials.server}</span>
                </div>
              </div>
            </div>
            <div className="flex items-center space-x-4">
              {/* Account Info and Status Indicators */}
              <div className="flex space-x-4">
                {/* Connection Status Indicator */}
                <div className={`px-3 py-2 rounded-lg font-semibold text-xs flex items-center space-x-2 ${
                  connectionStrength === 'good' ? 'bg-green-600 text-white' :
                  connectionStrength === 'weak' ? 'bg-yellow-600 text-black' :
                  connectionStrength === 'poor' ? 'bg-orange-600 text-white' : 'bg-red-600 text-white'
                }`}>
                  <div className={`w-2 h-2 rounded-full ${
                    connectionStrength === 'good' ? 'bg-green-300' :
                    connectionStrength === 'weak' ? 'bg-yellow-300' :
                    connectionStrength === 'poor' ? 'bg-orange-300' : 'bg-red-300'
                  }`}></div>
                  <span>
                    📡 {connectionStrength === 'good' ? 'Conexión Excelente' :
                        connectionStrength === 'weak' ? 'Señal Débil' :
                        connectionStrength === 'poor' ? 'Señal Mala' : '⚠️ DESCONECTADO'}
                  </span>
                </div>

                {/* Open Positions Indicator with Alert */}
                {hasOpenPositions && (
                  <div className={`px-3 py-2 rounded-lg font-semibold text-xs flex items-center space-x-2 ${
                    disconnectedWithPositions ? 'bg-red-600 text-white animate-pulse' : 'bg-blue-600 text-white'
                  }`}>
                    <span>📊</span>
                    <span>
                      {positions.length} Posición{positions.length !== 1 ? 'es' : ''} Abierta{positions.length !== 1 ? 's' : ''}
                    </span>
                    {disconnectedWithPositions && (
                      <span className="animate-ping">⚠️</span>
                    )}
                  </div>
                )}

                {/* Critical Alert Dismiss Button */}
                {(audioAlertActive || disconnectedWithPositions) && (
                  <button
                    onClick={dismissAlert}
                    className="px-3 py-2 bg-red-600 hover:bg-red-700 text-white rounded-lg font-semibold text-xs flex items-center space-x-2 animate-pulse"
                  >
                    <span>🔕</span>
                    <span>SILENCIAR ALERTA</span>
                  </button>
                )}

                {accountInfo && (
                  <div className={`px-4 py-2 rounded-lg font-semibold ${
                    accountInfo.margin_level > 200 ? 'bg-green-600 text-white' : 
                    accountInfo.margin_level > 100 ? 'bg-yellow-600 text-black' : 'bg-red-600 text-white'
                  }`}>
                    Balance: {formatCurrency(accountInfo.balance)}
                  </div>
                )}
                {riskMetrics && (
                  <div className={`px-4 py-2 rounded-lg font-semibold ${
                    riskMetrics.overall_risk_score <= 3 ? 'bg-green-600 text-white' :
                    riskMetrics.overall_risk_score <= 7 ? 'bg-yellow-600 text-black' : 'bg-red-600 text-white'
                  }`}>
                    Risk: {riskMetrics.overall_risk_score}/10
                  </div>
                )}
                {autoTradingStatus && (
                  <div className={`px-4 py-2 rounded-lg font-semibold ${
                    autoTradingStatus.is_active ? 'bg-purple-600 text-white' : 'bg-gray-600 text-gray-300'
                  }`}>
                    🤖 Auto-Trading: {autoTradingStatus.is_active ? 'ACTIVE' : 'STOPPED'}
                  </div>
                )}
                {lastUpdate && (
                  <div className="px-3 py-2 bg-gray-700 rounded-lg text-xs text-gray-300">
                    Updated: {lastUpdate.toLocaleTimeString()}
                  </div>
                )}
              </div>

              {/* Logout Button */}
              <button
                onClick={handleLogout}
                className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white rounded-lg font-semibold transition-all duration-200 hover:transform hover:scale-105 flex items-center space-x-2"
              >
                <span>🚪</span>
                <span>Logout</span>
              </button>

              {/* PWA Install Button */}
              {showInstallPrompt && !isStandalone && (
                <button
                  onClick={handleInstallPWA}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-semibold transition-all duration-200 hover:transform hover:scale-105 flex items-center space-x-2 animate-pulse"
                >
                  <span>📱</span>
                  <span>Instalar App</span>
                </button>
              )}
            </div>
          </div>
          
          <p className="text-center text-gray-400 mb-4">
            EMA Trend Filter • ATR Volatility • ROC Momentum • Volume Confirmation • Dynamic Risk Management
          </p>
          
          {/* Extended Trading Pairs Info */}
          <div className="bg-gradient-to-r from-blue-900 to-purple-900 rounded-lg p-4 mb-6">
            <div className="text-center">
              <h3 className="text-lg font-semibold text-blue-200 mb-2">📈 Pares de Trading Disponibles (14 Instrumentos)</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-7 gap-2 text-sm">
                {TRADING_PAIRS.map((pair) => (
                  <div key={pair} className={`px-2 py-1 rounded text-center font-semibold ${
                    ['XAUUSD', 'XAGUSD', 'USOIL', 'UKOIL'].includes(pair) 
                      ? 'bg-yellow-600 text-black' // Commodities
                      : ['EURJPY', 'GBPJPY', 'EURGBP'].includes(pair)
                      ? 'bg-green-600 text-white' // Cross pairs
                      : 'bg-blue-600 text-white' // Major pairs
                  }`}>
                    {pair === 'XAUUSD' ? '🥇 Gold' : 
                     pair === 'XAGUSD' ? '🥈 Silver' :
                     pair === 'USOIL' ? '🛢️ WTI Oil' :
                     pair === 'UKOIL' ? '🛢️ Brent Oil' : pair}
                  </div>
                ))}
              </div>
              <div className="text-xs text-gray-300 mt-2">
                <span className="text-blue-400">■ Forex Principales</span> • 
                <span className="text-green-400">■ Cruces</span> • 
                <span className="text-yellow-400">■ Commodities</span>
              </div>
            </div>
          </div>
          <div className="flex justify-center items-center space-x-4 flex-wrap mb-4">
            <div className={`px-4 py-2 rounded-lg ${isConnected ? 'bg-green-600' : 'bg-red-600'}`}>
              {isConnected ? '🟢 Advanced Engine Connected' : '🔴 Disconnected'}
            </div>
            {tradingStatus && (
              <div className={`px-4 py-2 rounded-lg ${
                tradingStatus.system_status === 'ACTIVE' ? 'bg-green-600' : 
                tradingStatus.system_status === 'PAUSED' ? 'bg-yellow-600' : 'bg-red-600'
              }`}>
                {tradingStatus.system_status} {tradingStatus.system_status !== 'ACTIVE' && `(${tradingStatus.reason})`}
              </div>
            )}
            {robotConfig && (
              <div className={`px-4 py-2 rounded-lg ${
                robotConfig.complexity_score <= 3 ? 'bg-blue-600' :
                robotConfig.complexity_score <= 7 ? 'bg-yellow-600' : 'bg-purple-600'
              }`}>
                🎛️ Complexity: {robotConfig.complexity_score}/10
              </div>
            )}
          </div>
          
          {/* Configuration Control Panel */}
          <div className="flex justify-center">
            <button
              onClick={() => setShowConfigPanel(!showConfigPanel)}
              className="bg-purple-600 hover:bg-purple-700 px-6 py-2 rounded-lg font-semibold transition-all"
            >
              {showConfigPanel ? '❌ Hide Config Panel' : '⚙️ Show Config Panel'}
            </button>
          </div>
        </div>

        {/* Robot Configuration Panel */}
        {showConfigPanel && robotConfig && configPresets && (
          <div className="bg-gray-800 p-6 rounded-lg mb-8 border-2 border-purple-500">
            <h3 className="text-2xl font-semibold mb-6 text-purple-400">🎛️ Robot Configuration Control</h3>
            
            {/* Preset Buttons */}
            <div className="mb-6">
              <h4 className="text-lg font-semibold mb-3 text-white">Quick Presets:</h4>
              <div className="flex space-x-4 flex-wrap gap-2">
                {Object.entries(configPresets).map(([key, preset]) => (
                  <button
                    key={key}
                    onClick={() => applyConfigPreset(key)}
                    className={`px-4 py-2 rounded-lg font-semibold transition-all ${
                      robotConfig.complexity_score === preset.complexity
                        ? 'bg-purple-600 text-white'
                        : key === 'simple' ? 'bg-blue-600 hover:bg-blue-700'
                        : key === 'advanced' ? 'bg-yellow-600 hover:bg-yellow-700'  
                        : 'bg-red-600 hover:bg-red-700'
                    }`}
                  >
                    {preset.name} ({preset.complexity}/10)
                  </button>
                ))}
              </div>
              <p className="text-sm text-gray-400 mt-2">
                Current: {robotConfig.active_count}/{robotConfig.total_features} features active
              </p>
            </div>

            {/* Feature Toggles */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              
              {/* Technical Analysis Features */}
              <div className="bg-gray-700 p-4 rounded-lg">
                <h5 className="font-semibold mb-3 text-green-400">📈 Technical Analysis</h5>
                
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-sm">EMA 200 Trend Filter</span>
                    <button
                      onClick={() => updateRobotConfig({enable_ema_trend_filter: !robotConfig.config.enable_ema_trend_filter})}
                      className={`w-12 h-6 rounded-full transition-all ${
                        robotConfig.config.enable_ema_trend_filter ? 'bg-green-500' : 'bg-gray-500'
                      }`}
                    >
                      <div className={`w-5 h-5 bg-white rounded-full transition-all ${
                        robotConfig.config.enable_ema_trend_filter ? 'translate-x-6' : 'translate-x-1'
                      }`}></div>
                    </button>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <span className="text-sm">ATR Volatility Filter</span>
                    <button
                      onClick={() => updateRobotConfig({enable_atr_volatility_filter: !robotConfig.config.enable_atr_volatility_filter})}
                      className={`w-12 h-6 rounded-full transition-all ${
                        robotConfig.config.enable_atr_volatility_filter ? 'bg-green-500' : 'bg-gray-500'
                      }`}
                    >
                      <div className={`w-5 h-5 bg-white rounded-full transition-all ${
                        robotConfig.config.enable_atr_volatility_filter ? 'translate-x-6' : 'translate-x-1'
                      }`}></div>
                    </button>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <span className="text-sm">ROC Momentum Filter</span>
                    <button
                      onClick={() => updateRobotConfig({enable_roc_momentum_filter: !robotConfig.config.enable_roc_momentum_filter})}
                      className={`w-12 h-6 rounded-full transition-all ${
                        robotConfig.config.enable_roc_momentum_filter ? 'bg-green-500' : 'bg-gray-500'
                      }`}
                    >
                      <div className={`w-5 h-5 bg-white rounded-full transition-all ${
                        robotConfig.config.enable_roc_momentum_filter ? 'translate-x-6' : 'translate-x-1'
                      }`}></div>
                    </button>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Volume Confirmation</span>
                    <button
                      onClick={() => updateRobotConfig({enable_volume_confirmation: !robotConfig.config.enable_volume_confirmation})}
                      className={`w-12 h-6 rounded-full transition-all ${
                        robotConfig.config.enable_volume_confirmation ? 'bg-green-500' : 'bg-gray-500'
                      }`}
                    >
                      <div className={`w-5 h-5 bg-white rounded-full transition-all ${
                        robotConfig.config.enable_volume_confirmation ? 'translate-x-6' : 'translate-x-1'
                      }`}></div>
                    </button>
                  </div>
                </div>
              </div>

              {/* Time & News Management */}
              <div className="bg-gray-700 p-4 rounded-lg">
                <h5 className="font-semibold mb-3 text-blue-400">⏰ Time & News</h5>
                
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Trading Time Windows</span>
                    <button
                      onClick={() => updateRobotConfig({enable_time_windows: !robotConfig.config.enable_time_windows})}
                      className={`w-12 h-6 rounded-full transition-all ${
                        robotConfig.config.enable_time_windows ? 'bg-green-500' : 'bg-gray-500'
                      }`}
                    >
                      <div className={`w-5 h-5 bg-white rounded-full transition-all ${
                        robotConfig.config.enable_time_windows ? 'translate-x-6' : 'translate-x-1'
                      }`}></div>
                    </button>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <span className="text-sm">News Event Pause</span>
                    <button
                      onClick={() => updateRobotConfig({enable_news_pause: !robotConfig.config.enable_news_pause})}
                      className={`w-12 h-6 rounded-full transition-all ${
                        robotConfig.config.enable_news_pause ? 'bg-green-500' : 'bg-gray-500'
                      }`}
                    >
                      <div className={`w-5 h-5 bg-white rounded-full transition-all ${
                        robotConfig.config.enable_news_pause ? 'translate-x-6' : 'translate-x-1'
                      }`}></div>
                    </button>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Market Close Avoidance</span>
                    <button
                      onClick={() => updateRobotConfig({enable_close_market_avoidance: !robotConfig.config.enable_close_market_avoidance})}
                      className={`w-12 h-6 rounded-full transition-all ${
                        robotConfig.config.enable_close_market_avoidance ? 'bg-green-500' : 'bg-gray-500'
                      }`}
                    >
                      <div className={`w-5 h-5 bg-white rounded-full transition-all ${
                        robotConfig.config.enable_close_market_avoidance ? 'translate-x-6' : 'translate-x-1'
                      }`}></div>
                    </button>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Fundamental Analysis</span>
                    <button
                      onClick={() => updateRobotConfig({enable_fundamental_analysis: !robotConfig.config.enable_fundamental_analysis})}
                      className={`w-12 h-6 rounded-full transition-all ${
                        robotConfig.config.enable_fundamental_analysis ? 'bg-green-500' : 'bg-gray-500'
                      }`}
                    >
                      <div className={`w-5 h-5 bg-white rounded-full transition-all ${
                        robotConfig.config.enable_fundamental_analysis ? 'translate-x-6' : 'translate-x-1'
                      }`}></div>
                    </button>
                  </div>
                </div>
              </div>

              {/* Advanced Features */}
              <div className="bg-gray-700 p-4 rounded-lg">
                <h5 className="font-semibold mb-3 text-purple-400">🚀 Advanced Features</h5>
                
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Trailing Stops</span>
                    <button
                      onClick={() => updateRobotConfig({enable_trailing_stops: !robotConfig.config.enable_trailing_stops})}
                      className={`w-12 h-6 rounded-full transition-all ${
                        robotConfig.config.enable_trailing_stops ? 'bg-green-500' : 'bg-gray-500'
                      }`}
                    >
                      <div className={`w-5 h-5 bg-white rounded-full transition-all ${
                        robotConfig.config.enable_trailing_stops ? 'translate-x-6' : 'translate-x-1'
                      }`}></div>
                    </button>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Dynamic Risk Sizing</span>
                    <button
                      onClick={() => updateRobotConfig({enable_dynamic_risk_sizing: !robotConfig.config.enable_dynamic_risk_sizing})}
                      className={`w-12 h-6 rounded-full transition-all ${
                        robotConfig.config.enable_dynamic_risk_sizing ? 'bg-green-500' : 'bg-gray-500'
                      }`}
                    >
                      <div className={`w-5 h-5 bg-white rounded-full transition-all ${
                        robotConfig.config.enable_dynamic_risk_sizing ? 'translate-x-6' : 'translate-x-1'
                      }`}></div>
                    </button>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Support/Resistance</span>
                    <button
                      onClick={() => updateRobotConfig({enable_support_resistance: !robotConfig.config.enable_support_resistance})}
                      className={`w-12 h-6 rounded-full transition-all ${
                        robotConfig.config.enable_support_resistance ? 'bg-green-500' : 'bg-gray-500'
                      }`}
                    >
                      <div className={`w-5 h-5 bg-white rounded-full transition-all ${
                        robotConfig.config.enable_support_resistance ? 'translate-x-6' : 'translate-x-1'
                      }`}></div>
                    </button>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Fibonacci Levels</span>
                    <button
                      onClick={() => updateRobotConfig({enable_fibonacci_levels: !robotConfig.config.enable_fibonacci_levels})}
                      className={`w-12 h-6 rounded-full transition-all ${
                        robotConfig.config.enable_fibonacci_levels ? 'bg-green-500' : 'bg-gray-500'
                      }`}
                    >
                      <div className={`w-5 h-5 bg-white rounded-full transition-all ${
                        robotConfig.config.enable_fibonacci_levels ? 'translate-x-6' : 'translate-x-1'
                      }`}></div>
                    </button>
                  </div>
                </div>
              </div>
            </div>

            {/* Auto-Trading Control Section */}
            <div className="mt-6 p-6 bg-gradient-to-r from-purple-900 to-indigo-900 rounded-lg border-2 border-purple-400">
              <h5 className="font-semibold mb-4 text-purple-200 text-lg">🤖 Auto-Trading Engine</h5>
              
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Control Panel */}
                <div className="space-y-4">
                  <div className="flex items-center justify-between p-4 bg-gray-800 rounded-lg">
                    <div>
                      <span className="text-lg font-semibold">Auto-Trading Status</span>
                      <p className="text-sm text-gray-400">
                        {autoTradingStatus?.is_active ? 'Engine is actively analyzing and executing trades' : 'Engine is stopped'}
                      </p>
                    </div>
                    <div className={`px-4 py-2 rounded-full font-bold text-white ${
                      autoTradingStatus?.is_active ? 'bg-green-500' : 'bg-red-500'
                    }`}>
                      {autoTradingStatus?.is_active ? '🟢 ACTIVE' : '🔴 STOPPED'}
                    </div>
                  </div>

                  <div className="flex space-x-3">
                    <button
                      onClick={startAutoTrading}
                      disabled={autoTradingStatus?.is_active}
                      className={`flex-1 py-3 px-6 rounded-lg font-semibold transition-all ${
                        !autoTradingStatus?.is_active
                          ? 'bg-green-600 hover:bg-green-700 text-white hover:transform hover:scale-105'
                          : 'bg-gray-600 text-gray-400 cursor-not-allowed'
                      }`}
                    >
                      🚀 START Auto-Trading
                    </button>
                    
                    <button
                      onClick={stopAutoTrading}
                      disabled={!autoTradingStatus?.is_active}
                      className={`flex-1 py-3 px-6 rounded-lg font-semibold transition-all ${
                        autoTradingStatus?.is_active
                          ? 'bg-red-600 hover:bg-red-700 text-white hover:transform hover:scale-105'
                          : 'bg-gray-600 text-gray-400 cursor-not-allowed'
                      }`}
                    >
                      🛑 STOP Auto-Trading
                    </button>
                  </div>

                  {/* Auto-Trading Metrics */}
                  {autoTradingStatus && (
                    <div className="grid grid-cols-2 gap-4">
                      <div className="bg-gray-800 p-3 rounded-lg text-center">
                        <p className="text-2xl font-bold text-green-400">
                          {autoTradingStatus.total_auto_trades || 0}
                        </p>
                        <p className="text-xs text-gray-400">Total Auto Trades</p>
                      </div>
                      
                      <div className="bg-gray-800 p-3 rounded-lg text-center">
                        <p className="text-2xl font-bold text-blue-400">
                          {autoTradingStatus.auto_win_rate ? (autoTradingStatus.auto_win_rate * 100).toFixed(1) : '0.0'}%
                        </p>
                        <p className="text-xs text-gray-400">Auto Win Rate</p>
                      </div>
                    </div>
                  )}
                </div>

                {/* Current Evaluations */}
                <div className="space-y-4">
                  <h6 className="font-semibold text-yellow-400">📊 Current Probability Analysis</h6>
                  
                  {Object.keys(currentEvaluations).length > 0 ? (
                    <div className="space-y-3">
                      {Object.entries(currentEvaluations).map(([symbol, evaluation]) => (
                        <div key={symbol} className="bg-gray-800 p-3 rounded-lg">
                          <div className="flex justify-between items-center mb-2">
                            <span className="font-semibold">{symbol}</span>
                            <div className={`px-2 py-1 rounded text-xs font-bold ${
                              evaluation.recommendation === 'STRONG_TRADE' ? 'bg-green-600' :
                              evaluation.recommendation === 'TRADE' ? 'bg-blue-600' :
                              evaluation.recommendation === 'WAIT' ? 'bg-yellow-600' : 'bg-red-600'
                            }`}>
                              {evaluation.recommendation}
                            </div>
                          </div>
                          
                          <div className="text-sm space-y-1">
                            <div className="flex justify-between">
                              <span className="text-gray-400">Success Probability:</span>
                              <span className={`font-bold ${
                                evaluation.success_probability >= 0.7 ? 'text-green-400' :
                                evaluation.success_probability >= 0.5 ? 'text-yellow-400' : 'text-red-400'
                              }`}>
                                {(evaluation.success_probability * 100).toFixed(1)}%
                              </span>
                            </div>
                            
                            <div className="flex justify-between">
                              <span className="text-gray-400">Confidence:</span>
                              <span className={`font-bold ${
                                evaluation.confidence_level === 'VERY_HIGH' ? 'text-green-400' :
                                evaluation.confidence_level === 'HIGH' ? 'text-blue-400' :
                                evaluation.confidence_level === 'MEDIUM' ? 'text-yellow-400' : 'text-red-400'
                              }`}>
                                {evaluation.confidence_level}
                              </span>
                            </div>
                            
                            {/* Show Current Leverage for this symbol */}
                            {currentLeverages[symbol] && (
                              <div className="flex justify-between">
                                <span className="text-gray-400">Current Leverage:</span>
                                <span className={`font-bold ${
                                  currentLeverages[symbol].recommended_leverage >= 50 ? 'text-purple-400' :
                                  currentLeverages[symbol].recommended_leverage >= 10 ? 'text-red-400' :
                                  currentLeverages[symbol].recommended_leverage >= 5 ? 'text-orange-400' :
                                  currentLeverages[symbol].recommended_leverage >= 3 ? 'text-yellow-400' : 'text-blue-400'
                                }`}>
                                  {currentLeverages[symbol].recommended_leverage?.toFixed(1)}x
                                </span>
                              </div>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  ) : (
                    <div className="bg-gray-800 p-4 rounded-lg text-center text-gray-400">
                      <p>⏳ Probability analysis will appear here when auto-trading is active</p>
                    </div>
                  )}
                </div>
              </div>

              {/* Auto-Trading History */}
              {autoTradingHistory.length > 0 && (
                <div className="mt-6">
                  <h6 className="font-semibold text-cyan-400 mb-3">📈 Recent Auto-Trades</h6>
                  <div className="bg-gray-800 rounded-lg overflow-hidden">
                    <div className="overflow-x-auto">
                      <table className="w-full text-sm">
                        <thead className="bg-gray-700">
                          <tr>
                            <th className="text-left py-2 px-3">Time</th>
                            <th className="text-left py-2 px-3">Symbol</th>
                            <th className="text-left py-2 px-3">Type</th>
                            <th className="text-left py-2 px-3">Probability</th>
                            <th className="text-left py-2 px-3">Leverage</th>
                            <th className="text-left py-2 px-3">Result</th>
                          </tr>
                        </thead>
                        <tbody>
                          {autoTradingHistory.slice(0, 5).map((trade, index) => (
                            <tr key={index} className="border-b border-gray-700">
                              <td className="py-2 px-3 text-xs">
                                {new Date(trade.timestamp).toLocaleTimeString()}
                              </td>
                              <td className="py-2 px-3 font-semibold">{trade.symbol}</td>
                              <td className={`py-2 px-3 font-bold ${trade.type === 'BUY' ? 'text-green-400' : 'text-red-400'}`}>
                                {trade.type}
                              </td>
                              <td className="py-2 px-3">
                                <span className="text-blue-400">{(trade.probability * 100).toFixed(1)}%</span>
                              </td>
                              <td className="py-2 px-3">
                                <span className={`font-bold ${
                                  trade.leverage >= 50 ? 'text-purple-400' :
                                  trade.leverage >= 10 ? 'text-red-400' :
                                  trade.leverage >= 5 ? 'text-orange-400' :
                                  trade.leverage >= 3 ? 'text-yellow-400' : 'text-blue-400'
                                }`}>
                                  {trade.leverage?.toFixed(1)}x
                                </span>
                              </td>
                              <td className="py-2 px-3">
                                {trade.final_profit !== undefined ? (
                                  <span className={trade.final_profit >= 0 ? 'text-green-400' : 'text-red-400'}>
                                    {trade.final_profit >= 0 ? '+' : ''}{formatCurrency(trade.final_profit)}
                                  </span>
                                ) : (
                                  <span className="text-yellow-400">Open</span>
                                )}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Leverage Management Control Section */}
            {leverageSettings && (
              <div className="mt-6 p-6 bg-gradient-to-r from-orange-900 to-red-900 rounded-lg border-2 border-orange-400">
                <h5 className="font-semibold mb-4 text-orange-200 text-lg">⚡ Leverage Management</h5>
                
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  {/* Manual Leverage Controls */}
                  <div className="space-y-4">
                    <h6 className="font-semibold text-yellow-400">🎛️ Manual Leverage Control</h6>
                    
                    <div className="bg-gray-800 p-4 rounded-lg">
                      <label className="block text-sm text-gray-400 mb-2">Base Leverage (Manual)</label>
                      <div className="flex items-center space-x-3">
                        <input
                          type="range"
                          min="0.1"
                          max="20"
                          step="0.1"
                          value={leverageSettings.manual_leverage || 1.0}
                          onChange={(e) => updateLeverageSettings({ manual_leverage: parseFloat(e.target.value) })}
                          className="flex-1"
                        />
                        <span className="text-lg font-bold text-orange-400 w-16">
                          {leverageSettings.manual_leverage?.toFixed(1)}x
                        </span>
                      </div>
                      <div className="text-xs text-gray-400 mt-1">
                        Range: 0.1x - 20x • Current: {leverageSettings.manual_leverage?.toFixed(1)}x
                      </div>
                    </div>

                    <div className="bg-gray-800 p-4 rounded-lg">
                      <label className="block text-sm text-gray-400 mb-2">Maximum Leverage Limit</label>
                      <div className="flex items-center space-x-3">
                        <input
                          type="range"
                          min="1"
                          max="100"
                          step="1"
                          value={leverageSettings.max_leverage || 10.0}
                          onChange={(e) => updateLeverageSettings({ max_leverage: parseFloat(e.target.value) })}
                          className="flex-1"
                        />
                        <span className="text-lg font-bold text-red-400 w-16">
                          {leverageSettings.max_leverage?.toFixed(0)}x
                        </span>
                      </div>
                      <div className="text-xs text-gray-400 mt-1">
                        Standard limit: 1x - 100x • Current: {leverageSettings.max_leverage?.toFixed(0)}x
                      </div>
                    </div>

                    <div className="bg-gray-800 p-4 rounded-lg">
                      <label className="block text-sm text-gray-400 mb-2">Absolute Maximum Leverage (Ultra High Prob)</label>
                      <div className="flex items-center space-x-3">
                        <input
                          type="range"
                          min="50"
                          max="500"
                          step="10"
                          value={leverageSettings.absolute_max_leverage || 400.0}
                          onChange={(e) => updateLeverageSettings({ absolute_max_leverage: parseFloat(e.target.value) })}
                          className="flex-1"
                        />
                        <span className="text-lg font-bold text-purple-400 w-16">
                          {leverageSettings.absolute_max_leverage?.toFixed(0)}x
                        </span>
                      </div>
                      <div className="text-xs text-gray-400 mt-1">
                        Ultra high leverage: 50x - 500x • Current: {leverageSettings.absolute_max_leverage?.toFixed(0)}x
                      </div>
                    </div>
                    
                    <div className="flex items-center justify-between p-3 bg-gray-800 rounded-lg">
                      <div>
                        <span className="text-sm font-semibold">Dynamic Leverage</span>
                        <p className="text-xs text-gray-400">Auto-adjust leverage based on probability</p>
                      </div>
                      <button
                        onClick={() => updateLeverageSettings({ enable_dynamic_leverage: !leverageSettings.enable_dynamic_leverage })}
                        className={`w-12 h-6 rounded-full transition-all ${
                          leverageSettings.enable_dynamic_leverage ? 'bg-orange-500' : 'bg-gray-500'
                        }`}
                      >
                        <div className={`w-5 h-5 bg-white rounded-full transition-all ${
                          leverageSettings.enable_dynamic_leverage ? 'translate-x-6' : 'translate-x-1'
                        }`}></div>
                      </button>
                    </div>
                  </div>

                  {/* Dynamic Leverage Settings */}
                  <div className="space-y-4">
                    <h6 className="font-semibold text-yellow-400">🚀 Dynamic Leverage Settings</h6>
                    
                    {leverageSettings.enable_dynamic_leverage && (
                      <>
                        <div className="bg-gray-800 p-4 rounded-lg">
                          <label className="block text-sm text-gray-400 mb-2">High Probability Threshold</label>
                          <div className="flex items-center space-x-3">
                            <input
                              type="range"
                              min="0.6"
                              max="0.95"
                              step="0.01"
                              value={leverageSettings.min_probability_for_high_leverage || 0.8}
                              onChange={(e) => updateLeverageSettings({ min_probability_for_high_leverage: parseFloat(e.target.value) })}
                              className="flex-1"
                            />
                            <span className="text-lg font-bold text-green-400 w-16">
                              {(leverageSettings.min_probability_for_high_leverage * 100)?.toFixed(0)}%
                            </span>
                          </div>
                          <div className="text-xs text-gray-400 mt-1">
                            Minimum probability needed for high leverage multiplier
                          </div>
                        </div>

                        <div className="bg-gray-800 p-4 rounded-lg">
                          <label className="block text-sm text-gray-400 mb-2">High Probability Multiplier</label>
                          <div className="flex items-center space-x-3">
                            <input
                              type="range"
                              min="1"
                              max="5"
                              step="0.1"
                              value={leverageSettings.leverage_multiplier_high_prob || 3.0}
                              onChange={(e) => updateLeverageSettings({ leverage_multiplier_high_prob: parseFloat(e.target.value) })}
                              className="flex-1"
                            />
                            <span className="text-lg font-bold text-yellow-400 w-16">
                              {leverageSettings.leverage_multiplier_high_prob?.toFixed(1)}x
                            </span>
                          </div>
                          <div className="text-xs text-gray-400 mt-1">
                            Multiplier for high probability trades (80%+)
                          </div>
                        </div>

                        <div className="bg-gray-800 p-4 rounded-lg">
                          <label className="block text-sm text-gray-400 mb-2">Very High Probability Multiplier</label>
                          <div className="flex items-center space-x-3">
                            <input
                              type="range"
                              min="1"
                              max="8"
                              step="0.1"
                              value={leverageSettings.leverage_multiplier_very_high_prob || 5.0}
                              onChange={(e) => updateLeverageSettings({ leverage_multiplier_very_high_prob: parseFloat(e.target.value) })}
                              className="flex-1"
                            />
                            <span className="text-lg font-bold text-red-400 w-16">
                              {leverageSettings.leverage_multiplier_very_high_prob?.toFixed(1)}x
                            </span>
                          </div>
                          <div className="text-xs text-gray-400 mt-1">
                            Multiplier for very high probability trades (90%+)
                          </div>
                        </div>

                        <div className="bg-gray-800 p-4 rounded-lg">
                          <label className="block text-sm text-gray-400 mb-2">Ultra High Probability Threshold</label>
                          <div className="flex items-center space-x-3">
                            <input
                              type="range"
                              min="0.95"
                              max="0.99"
                              step="0.001"
                              value={leverageSettings.min_probability_for_ultra_high_leverage || 0.98}
                              onChange={(e) => updateLeverageSettings({ min_probability_for_ultra_high_leverage: parseFloat(e.target.value) })}
                              className="flex-1"
                            />
                            <span className="text-lg font-bold text-purple-400 w-16">
                              {(leverageSettings.min_probability_for_ultra_high_leverage * 100)?.toFixed(1)}%
                            </span>
                          </div>
                          <div className="text-xs text-gray-400 mt-1">
                            Minimum probability needed for ultra high leverage (95%-99%)
                          </div>
                        </div>

                        <div className="bg-gray-800 p-4 rounded-lg">
                          <label className="block text-sm text-gray-400 mb-2">Ultra High Probability Multiplier</label>
                          <div className="flex items-center space-x-3">
                            <input
                              type="range"
                              min="10"
                              max="100"
                              step="1"
                              value={leverageSettings.leverage_multiplier_ultra_high_prob || 50.0}
                              onChange={(e) => updateLeverageSettings({ leverage_multiplier_ultra_high_prob: parseFloat(e.target.value) })}
                              className="flex-1"
                            />
                            <span className="text-lg font-bold text-purple-400 w-16">
                              {leverageSettings.leverage_multiplier_ultra_high_prob?.toFixed(0)}x
                            </span>
                          </div>
                          <div className="text-xs text-gray-400 mt-1">
                            Multiplier for ultra high probability trades (98%+) - MAX 400x TOTAL
                          </div>
                        </div>
                      </>
                    )}
                    
                    {!leverageSettings.enable_dynamic_leverage && (
                      <div className="bg-gray-800 p-4 rounded-lg text-center text-gray-400">
                        <p>🔒 Dynamic leverage is disabled</p>
                        <p className="text-xs mt-1">Enable dynamic leverage to access these settings</p>
                      </div>
                    )}
                  </div>
                </div>

                {/* Current Leverage Preview */}
                <div className="mt-6 p-4 bg-gray-800 rounded-lg">
                  <h6 className="font-semibold text-cyan-400 mb-3">📊 Current Leverage Preview</h6>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    {TRADING_PAIRS.map((symbol) => {
                      const leverage = currentLeverages[symbol];
                      if (!leverage) return null;
                      
                      return (
                        <div key={symbol} className="text-center">
                          <div className="text-sm font-semibold text-gray-300">{symbol}</div>
                          <div className={`text-2xl font-bold ${
                            leverage.recommended_leverage >= 50 ? 'text-purple-400' :
                            leverage.recommended_leverage >= 10 ? 'text-red-400' :
                            leverage.recommended_leverage >= 5 ? 'text-orange-400' :
                            leverage.recommended_leverage >= 3 ? 'text-yellow-400' : 'text-blue-400'
                          }`}>
                            {leverage.recommended_leverage?.toFixed(1)}x
                          </div>
                          <div className={`text-xs px-2 py-1 rounded ${
                            leverage.probability_tier === 'ULTRA_HIGH' ? 'bg-purple-600' :
                            leverage.probability_tier === 'VERY_HIGH' ? 'bg-red-600' :
                            leverage.probability_tier === 'HIGH' ? 'bg-yellow-600' : 'bg-blue-600'
                          }`}>
                            {leverage.probability_tier}
                          </div>
                          <div className="text-xs text-gray-400 mt-1">
                            {(leverage.current_probability * 100).toFixed(1)}% probability
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>
            )}

            {/* Configuration Summary */}
            <div className="mt-6 p-4 bg-gray-700 rounded-lg">
              <h5 className="font-semibold mb-2 text-yellow-400">📊 Configuration Summary</h5>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                <div>
                  <span className="text-gray-400">Active Features:</span>
                  <span className="ml-2 font-bold text-green-400">{robotConfig.active_count}/{robotConfig.total_features}</span>
                </div>
                <div>
                  <span className="text-gray-400">Complexity Score:</span>
                  <span className={`ml-2 font-bold ${
                    robotConfig.complexity_score <= 3 ? 'text-blue-400' :
                    robotConfig.complexity_score <= 7 ? 'text-yellow-400' : 'text-purple-400'
                  }`}>
                    {robotConfig.complexity_score}/10
                  </span>
                </div>
                <div>
                  <span className="text-gray-400">Risk per Trade:</span>
                  <span className="ml-2 font-bold text-orange-400">{(robotConfig.config.max_risk_per_trade * 100).toFixed(1)}%</span>
                </div>
                <div>
                  <span className="text-gray-400">Max Positions:</span>
                  <span className="ml-2 font-bold text-cyan-400">{robotConfig.config.max_positions}</span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Enhanced Account Overview */}
        {accountInfo && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <div className="bg-gray-800 p-6 rounded-lg">
              <h3 className="text-lg font-semibold mb-2">Balance</h3>
              <p className="text-2xl font-bold text-green-400">
                {formatCurrency(accountInfo.balance)}
              </p>
              <p className="text-sm text-gray-400">
                Total Return: {formatPercentage(accountInfo.total_return_percentage)}
              </p>
            </div>
            <div className="bg-gray-800 p-6 rounded-lg">
              <h3 className="text-lg font-semibold mb-2">Equity</h3>
              <p className="text-2xl font-bold text-blue-400">
                {formatCurrency(accountInfo.equity)}
              </p>
              <p className="text-sm text-gray-400">
                Free Margin: {formatCurrency(accountInfo.free_margin)}
              </p>
            </div>
            <div className="bg-gray-800 p-6 rounded-lg">
              <h3 className="text-lg font-semibold mb-2">Current Profit</h3>
              <p className={`text-2xl font-bold ${accountInfo.profit >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                {formatCurrency(accountInfo.profit)}
              </p>
              <p className="text-sm text-gray-400">
                Margin Level: {accountInfo.margin_level.toFixed(1)}%
              </p>
            </div>
            <div className="bg-gray-800 p-6 rounded-lg">
              <h3 className="text-lg font-semibold mb-2">Drawdown</h3>
              <p className={`text-2xl font-bold ${accountInfo.current_drawdown < 5 ? 'text-green-400' : 'text-yellow-400'}`}>
                {accountInfo.current_drawdown.toFixed(2)}%
              </p>
              <p className="text-sm text-gray-400">
                Max DD: {accountInfo.max_drawdown_reached.toFixed(2)}%
              </p>
            </div>
          </div>
        )}

        {/* Advanced Risk Management Panel */}
        {riskMetrics && (
          <div className="bg-gray-800 p-6 rounded-lg mb-8">
            <h3 className="text-xl font-semibold mb-4">🛡️ Advanced Risk Management</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-6 gap-4">
              <div>
                <p className="text-sm text-gray-400">Daily P&L</p>
                <p className={`text-lg font-bold ${riskMetrics.daily_pnl >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                  {formatCurrency(riskMetrics.daily_pnl)}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-400">Positions</p>
                <p className="text-lg font-bold text-blue-400">
                  {riskMetrics.total_positions}/3
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-400">Risk Score</p>
                <p className={`text-lg font-bold ${getRiskColor(riskMetrics.overall_risk_score)}`}>
                  {riskMetrics.overall_risk_score}/10
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-400">Session</p>
                <p className={`text-lg font-bold ${riskMetrics.trading_session_active ? 'text-green-400' : 'text-red-400'}`}>
                  {riskMetrics.trading_session_active ? '✅ Active' : '❌ Closed'}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-400">News Filter</p>
                <p className={`text-lg font-bold ${riskMetrics.news_restriction_active ? 'text-red-400' : 'text-green-400'}`}>
                  {riskMetrics.news_restriction_active ? '🚫 Paused' : '✅ Clear'}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-400">Volatility</p>
                <p className="text-lg font-bold text-yellow-400">
                  {riskMetrics.volatility_condition}
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Performance Metrics */}
        {performance && performance.total_trades > 0 && (
          <div className="bg-gray-800 p-6 rounded-lg mb-8">
            <h3 className="text-xl font-semibold mb-4">📊 Performance Analytics</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4">
              <div>
                <p className="text-sm text-gray-400">Win Rate</p>
                <p className={`text-lg font-bold ${performance.win_rate > 0.5 ? 'text-green-400' : 'text-red-400'}`}>
                  {(performance.win_rate * 100).toFixed(1)}%
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-400">Profit Factor</p>
                <p className={`text-lg font-bold ${performance.profit_factor > 1 ? 'text-green-400' : 'text-red-400'}`}>
                  {performance.profit_factor.toFixed(2)}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-400">Sharpe Ratio</p>
                <p className={`text-lg font-bold ${performance.sharpe_ratio > 1 ? 'text-green-400' : 'text-yellow-400'}`}>
                  {performance.sharpe_ratio.toFixed(2)}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-400">Total Trades</p>
                <p className="text-lg font-bold text-blue-400">
                  {performance.total_trades}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-400">Avg Win/Loss</p>
                <p className="text-lg font-bold text-yellow-400">
                  {formatCurrency(performance.average_win)} / {formatCurrency(performance.average_loss)}
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Economic Intelligence Dashboard */}
        {(economicCalendar.length > 0 || marketNews.length > 0) && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            
            {/* Economic Calendar */}
            {economicCalendar.length > 0 && (
              <div className="bg-gray-800 p-6 rounded-lg">
                <h3 className="text-xl font-semibold mb-4 text-orange-400">📅 Economic Calendar</h3>
                <div className="space-y-3">
                  {economicCalendar.slice(0, 4).map((event, index) => (
                    <div key={index} className="bg-gray-700 p-3 rounded-lg">
                      <div className="flex justify-between items-start mb-2">
                        <h4 className="font-semibold text-sm">{event.title}</h4>
                        <div className={`px-2 py-1 rounded text-xs font-bold ${
                          event.importance === 'HIGH' ? 'bg-red-600' :
                          event.importance === 'MEDIUM' ? 'bg-yellow-600' : 'bg-blue-600'
                        }`}>
                          {event.importance}
                        </div>
                      </div>
                      <div className="flex justify-between text-xs text-gray-400">
                        <span>{event.country} ({event.currency})</span>
                        <span>{new Date(event.datetime).toLocaleDateString()} {new Date(event.datetime).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</span>
                      </div>
                      {event.forecast && (
                        <div className="flex justify-between text-xs mt-2">
                          <span className="text-gray-400">Forecast: {event.forecast}</span>
                          {event.previous && <span className="text-gray-400">Previous: {event.previous}</span>}
                        </div>
                      )}
                      <div className="flex justify-between text-xs mt-1">
                        <span className="text-gray-400">Impact Score: {event.impact_score.toFixed(1)}</span>
                        <span className="text-gray-400">Affects: {event.affects_pairs.join(', ')}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Market News */}
            {marketNews.length > 0 && (
              <div className="bg-gray-800 p-6 rounded-lg">
                <h3 className="text-xl font-semibold mb-4 text-cyan-400">📰 Market News</h3>
                <div className="space-y-3">
                  {marketNews.slice(0, 4).map((news, index) => (
                    <div key={index} className="bg-gray-700 p-3 rounded-lg">
                      <div className="flex justify-between items-start mb-2">
                        <h4 className="font-semibold text-sm leading-tight">{news.title}</h4>
                        <div className={`px-2 py-1 rounded text-xs font-bold ${
                          news.sentiment === 'BULLISH' ? 'bg-green-600' :
                          news.sentiment === 'BEARISH' ? 'bg-red-600' : 'bg-gray-600'
                        }`}>
                          {news.sentiment}
                        </div>
                      </div>
                      <p className="text-xs text-gray-300 mb-2 line-clamp-2">
                        {news.summary.slice(0, 120)}...
                      </p>
                      <div className="flex justify-between text-xs text-gray-400">
                        <span>{news.source}</span>
                        <span>Score: {news.sentiment_score.toFixed(2)}</span>
                      </div>
                      {news.affected_currencies.length > 0 && (
                        <div className="text-xs text-gray-400 mt-1">
                          Currencies: {news.affected_currencies.join(', ')}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
        {/* Enhanced Market Overview with Fundamental Analysis */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
          {TRADING_PAIRS.map(symbol => {
            const market = marketData[symbol];
            const indicator = indicators[symbol];
            const conditions = marketConditions[symbol];
            const signal = signals[symbol];
            const fundamental = fundamentalAnalysis[symbol];
            
            return (
              <div key={symbol} className="bg-gray-800 p-6 rounded-lg trading-card">
                <div className="flex justify-between items-center mb-4">
                  <h3 className="text-xl font-semibold">{symbol}</h3>
                  <div className="flex space-x-2">
                    {signal && (
                      <div className={`px-3 py-1 rounded-full text-sm font-bold ${getSignalColor(signal.signal)}`}>
                        {signal.signal} ({(signal.confidence * 100).toFixed(0)}%)
                      </div>
                    )}
                    {conditions && (
                      <div className={`px-3 py-1 rounded-full text-xs font-bold bg-gray-700 ${getConditionColor(conditions.overall_condition)}`}>
                        {conditions.overall_condition}
                      </div>
                    )}
                  </div>
                </div>
                
                {/* Market Data */}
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
                      <span className="text-gray-400">24h Change:</span>
                      <span className={`font-mono ${market.price_change_percentage >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                        {formatPercentage(market.price_change_percentage)}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-400">Volatility:</span>
                      <span className={`font-mono ${
                        market.volatility_rank === 'LOW' ? 'text-blue-400' :
                        market.volatility_rank === 'HIGH' ? 'text-red-400' : 'text-green-400'
                      }`}>
                        {market.volatility_rank}
                      </span>
                    </div>
                  </div>
                )}
                
                {/* Advanced Technical Indicators */}
                {indicator && (
                  <div className="space-y-2 mb-4">
                    <div className="text-sm font-semibold text-gray-300 mb-2">📈 Technical Analysis</div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-400">Trend (EMA):</span>
                      <span className={`font-mono ${getTrendColor(indicator.trend_direction)}`}>
                        {indicator.trend_direction} ({(indicator.trend_strength * 100).toFixed(0)}%)
                      </span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-400">RSI:</span>
                      <span className={`font-mono ${
                        indicator.rsi < 40 ? 'text-green-400' : 
                        indicator.rsi > 60 ? 'text-red-400' : 'text-yellow-400'
                      }`}>
                        {indicator.rsi.toFixed(1)}
                      </span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-400">ATR:</span>
                      <span className={`font-mono ${
                        indicator.volatility_regime === 'LOW' ? 'text-blue-400' :
                        indicator.volatility_regime === 'HIGH' ? 'text-red-400' : 'text-green-400'
                      }`}>
                        {indicator.atr.toFixed(4)} ({indicator.volatility_regime})
                      </span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-400">ROC Momentum:</span>
                      <span className={`font-mono ${indicator.momentum_score > 0 ? 'text-green-400' : 'text-red-400'}`}>
                        {indicator.momentum_score.toFixed(2)}
                      </span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-400">Volume:</span>
                      <span className={`font-mono ${indicator.volume_confirmation ? 'text-green-400' : 'text-gray-400'}`}>
                        {indicator.volume_confirmation ? '✅ Confirmed' : '⚠️ Low'}
                      </span>
                    </div>
                  </div>
                )}

                {/* Fundamental Analysis */}
                {fundamental && (
                  <div className="space-y-2 mb-4">
                    <div className="text-sm font-semibold text-gray-300 mb-2">🧠 Fundamental Analysis</div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-400">Overall Bias:</span>
                      <span className={`font-mono ${
                        fundamental.overall_bias === 'BULLISH' ? 'text-green-400' :
                        fundamental.overall_bias === 'BEARISH' ? 'text-red-400' : 'text-yellow-400'
                      }`}>
                        {fundamental.overall_bias} ({(fundamental.confidence * 100).toFixed(0)}%)
                      </span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-400">Rate Differential:</span>
                      <span className={`font-mono ${fundamental.interest_rate_differential > 0 ? 'text-green-400' : 'text-red-400'}`}>
                        {fundamental.interest_rate_differential.toFixed(2)}%
                      </span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-400">News Risk:</span>
                      <span className={`font-mono ${
                        fundamental.news_risk_level === 'LOW' ? 'text-green-400' :
                        fundamental.news_risk_level === 'HIGH' ? 'text-red-400' : 'text-yellow-400'
                      }`}>
                        {fundamental.news_risk_level}
                      </span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-400">Events Today:</span>
                      <span className="font-mono text-blue-400">
                        {fundamental.upcoming_events.length}
                      </span>
                    </div>
                  </div>
                )}

                {/* Market Conditions Summary */}
                {conditions && (
                  <div className="bg-gray-700 p-3 rounded mb-4">
                    <div className="text-xs space-y-1">
                      <div className="flex justify-between">
                        <span>Trend Filter:</span>
                        <span className={conditions.is_trending ? 'text-green-400' : 'text-red-400'}>
                          {conditions.is_trending ? '✅' : '❌'}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>Volatility OK:</span>
                        <span className={conditions.volatility_suitable ? 'text-green-400' : 'text-red-400'}>
                          {conditions.volatility_suitable ? '✅' : '❌'}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>Trading Hours:</span>
                        <span className={conditions.time_window_open ? 'text-green-400' : 'text-red-400'}>
                          {conditions.time_window_open ? '✅' : '❌'}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span>News Clear:</span>
                        <span className={!conditions.news_restriction ? 'text-green-400' : 'text-red-400'}>
                          {!conditions.news_restriction ? '✅' : '❌'}
                        </span>
                      </div>
                    </div>
                  </div>
                )}
                
                <button
                  onClick={() => executeAdvancedTrade(symbol)}
                  disabled={tradingStatus && !tradingStatus.trading_allowed}
                  className={`w-full py-3 px-4 rounded-lg font-semibold transition-all ${
                    tradingStatus && tradingStatus.trading_allowed
                      ? 'bg-blue-600 hover:bg-blue-700 text-white hover:transform hover:scale-105' 
                      : 'bg-gray-600 text-gray-400 cursor-not-allowed'
                  }`}
                >
                  Execute Hybrid Trade
                </button>
              </div>
            );
          })}
        </div>

        {/* Enhanced Open Positions */}
        {positions.length > 0 && (
          <div className="bg-gray-800 p-6 rounded-lg mb-8">
            <h3 className="text-xl font-semibold mb-4">📋 Open Positions (Enhanced)</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-gray-700">
                    <th className="text-left py-2">Symbol</th>
                    <th className="text-left py-2">Type</th>
                    <th className="text-left py-2">Volume</th>
                    <th className="text-left py-2">Entry</th>
                    <th className="text-left py-2">Current</th>
                    <th className="text-left py-2">P&L</th>
                    <th className="text-left py-2">P&L %</th>
                    <th className="text-left py-2">R:R</th>
                    <th className="text-left py-2">Trailing</th>
                    <th className="text-left py-2">Action</th>
                  </tr>
                </thead>
                <tbody>
                  {positions.map((position) => (
                    <tr key={position.id} className="border-b border-gray-700">
                      <td className="py-3 font-semibold">{position.symbol}</td>
                      <td className={`py-3 font-bold ${position.type === 'BUY' ? 'text-green-400' : 'text-red-400'}`}>
                        {position.type}
                      </td>
                      <td className="py-3">{position.volume}</td>
                      <td className="py-3 font-mono text-sm">
                        {position.open_price.toFixed(position.symbol === 'USDJPY' ? 2 : 4)}
                      </td>
                      <td className="py-3 font-mono text-sm">
                        {position.current_price.toFixed(position.symbol === 'USDJPY' ? 2 : 4)}
                      </td>
                      <td className={`py-3 font-semibold ${position.profit >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                        {formatCurrency(position.profit)}
                      </td>
                      <td className={`py-3 font-semibold ${position.profit_percentage >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                        {formatPercentage(position.profit_percentage)}
                      </td>
                      <td className="py-3 text-blue-400">
                        {position.risk_reward_ratio.toFixed(1)}:1
                      </td>
                      <td className="py-3">
                        <span className={`text-xs px-2 py-1 rounded ${
                          position.trailing_stop_active ? 'bg-green-600' : 'bg-gray-600'
                        }`}>
                          {position.trailing_stop_active ? 'Active' : 'Inactive'}
                        </span>
                      </td>
                      <td className="py-3">
                        <button
                          onClick={() => closeEnhancedPosition(position.id)}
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

        {/* Enhanced Strategy Info */}
        <div className="bg-gray-800 p-6 rounded-lg">
          <h3 className="text-xl font-semibold mb-4">🧠 Advanced Trading Strategy v2.0</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div>
              <h4 className="font-semibold mb-3 text-green-400">📈 Technical Filters</h4>
              <ul className="text-sm text-gray-300 space-y-1">
                <li>🎯 <strong>Trend Filter:</strong> EMA 200 confirms trend direction</li>
                <li>📊 <strong>Volatility Filter:</strong> ATR prevents extreme volatility trades</li>
                <li>⚡ <strong>Momentum Filter:</strong> ROC confirms price momentum</li>
                <li>🌊 <strong>Volume Filter:</strong> Volume confirmation required</li>
                <li>🎪 <strong>Market Structure:</strong> Support/resistance levels</li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-3 text-blue-400">🛡️ Advanced Risk Management</h4>
              <ul className="text-sm text-gray-300 space-y-1">
                <li>💰 <strong>Dynamic TP/SL:</strong> ATR-based position sizing</li>
                <li>🎯 <strong>Trailing Stops:</strong> Move to breakeven at 50% TP</li>
                <li>📉 <strong>Max Drawdown:</strong> 10% absolute limit</li>
                <li>⏰ <strong>Time Management:</strong> Trading windows 9:30-11:30, 14:00-16:00 EST</li>
                <li>📰 <strong>News Filter:</strong> 30min pause around high-impact events</li>
              </ul>
            </div>
          </div>
          
          <div className="mt-6 pt-4 border-t border-gray-700">
            <h4 className="font-semibold mb-3 text-purple-400">🤖 AI-Enhanced Features</h4>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
              <div>
                <strong className="text-yellow-400">Market Conditions Assessment:</strong>
                <p className="text-gray-300">Real-time evaluation of 6+ market factors</p>
              </div>
              <div>
                <strong className="text-yellow-400">Dynamic Position Sizing:</strong>
                <p className="text-gray-300">Signal confidence-based volume adjustment</p>
              </div>
              <div>
                <strong className="text-yellow-400">Performance Analytics:</strong>
                <p className="text-gray-300">Sharpe ratio, profit factor, win rate tracking</p>
              </div>
            </div>
          </div>
        </div>

        {/* Market Status */}
        <div className="mt-8 text-center text-gray-400">
          <p>🏦 Markets are currently closed (Sunday). Perfect time for testing advanced features! 🧪</p>
          <p className="text-xs mt-2">
            Advanced Trading Robot v2.0 with professional-grade filters and risk management.
          </p>
        </div>
      </div>
    </div>
  );
};

function App() {
  return (
    <div className="App">
      <AdvancedTradingDashboard />
    </div>
  );
}

export default App;