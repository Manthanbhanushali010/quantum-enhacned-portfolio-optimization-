'use client';

import React, { useState } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { TrendingUp, TrendingDown, Star, Zap, Shield, Leaf } from 'lucide-react';
import { motion } from 'framer-motion';

// Mock portfolio data for demonstration
const mockPortfolio = [
  {
    symbol: 'AAPL',
    name: 'Apple Inc.',
    allocation: 15.2,
    price: 175.43,
    change24h: 2.34,
    quantumScore: 87.5,
    sharpeRatio: 1.45,
    volatility: 0.18,
    esgScore: 85,
  },
  {
    symbol: 'MSFT',
    name: 'Microsoft Corporation',
    allocation: 12.8,
    price: 378.85,
    change24h: -1.23,
    quantumScore: 92.1,
    sharpeRatio: 1.67,
    volatility: 0.22,
    esgScore: 88,
  },
  {
    symbol: 'GOOGL',
    name: 'Alphabet Inc.',
    allocation: 10.5,
    price: 142.56,
    change24h: 0.87,
    quantumScore: 89.3,
    sharpeRatio: 1.23,
    volatility: 0.25,
    esgScore: 82,
  },
  {
    symbol: 'TSLA',
    name: 'Tesla Inc.',
    allocation: 8.7,
    price: 248.42,
    change24h: 3.45,
    quantumScore: 94.2,
    sharpeRatio: 1.89,
    volatility: 0.35,
    esgScore: 95,
  },
  {
    symbol: 'NVDA',
    name: 'NVIDIA Corporation',
    allocation: 9.3,
    price: 485.09,
    change24h: -0.92,
    quantumScore: 96.8,
    sharpeRatio: 2.12,
    volatility: 0.28,
    esgScore: 78,
  },
  {
    symbol: 'AMZN',
    name: 'Amazon.com Inc.',
    allocation: 11.2,
    price: 145.24,
    change24h: 1.56,
    quantumScore: 85.7,
    sharpeRatio: 1.34,
    volatility: 0.20,
    esgScore: 80,
  },
];

export default function PortfolioAllocation() {
  const { appState } = useWebSocket();
  const [portfolio] = useState(mockPortfolio);
  const [sortBy, setSortBy] = useState<'allocation' | 'quantumScore' | 'sharpeRatio' | 'esgScore'>('allocation');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');

  const sortedPortfolio = [...portfolio].sort((a, b) => {
    const aValue = a[sortBy];
    const bValue = b[sortBy];
    return sortOrder === 'desc' ? bValue - aValue : aValue - bValue;
  });

  const totalAllocation = portfolio.reduce((sum, asset) => sum + asset.allocation, 0);

  const getQuantumScoreColor = (score: number) => {
    if (score >= 90) return 'text-green-400';
    if (score >= 80) return 'text-yellow-400';
    if (score >= 70) return 'text-orange-400';
    return 'text-red-400';
  };

  const getSharpeRatioColor = (ratio: number) => {
    if (ratio >= 1.5) return 'text-green-400';
    if (ratio >= 1.0) return 'text-yellow-400';
    return 'text-red-400';
  };

  const getESGScoreColor = (score: number) => {
    if (score >= 85) return 'text-green-400';
    if (score >= 70) return 'text-yellow-400';
    return 'text-red-400';
  };

  const handleSort = (column: typeof sortBy) => {
    if (sortBy === column) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(column);
      setSortOrder('desc');
    }
  };

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-green-400 to-emerald-500">
            <TrendingUp className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Portfolio Allocation</h2>
        </div>
        <div className="text-right">
          <div className="text-2xl font-bold text-white">${(1000000 * totalAllocation / 100).toLocaleString()}</div>
          <div className="text-sm text-gray-400">Total Portfolio Value</div>
        </div>
      </div>

      {/* Sort Controls */}
      <div className="flex gap-2 mb-4">
        {[
          { key: 'allocation', label: 'Allocation', icon: TrendingUp },
          { key: 'quantumScore', label: 'Quantum Score', icon: Zap },
          { key: 'sharpeRatio', label: 'Sharpe Ratio', icon: Star },
          { key: 'esgScore', label: 'ESG Score', icon: Leaf },
        ].map(({ key, label, icon: Icon }) => (
          <motion.button
            key={key}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => handleSort(key as typeof sortBy)}
            className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-300 ${
              sortBy === key
                ? 'bg-gradient-to-r from-blue-500 to-purple-600 text-white'
                : 'bg-gray-800/50 text-gray-300 hover:bg-gray-700/50'
            }`}
          >
            <Icon className="w-4 h-4" />
            {label}
          </motion.button>
        ))}
      </div>

      {/* Portfolio Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-4">
        {sortedPortfolio.map((asset, index) => (
          <motion.div
            key={asset.symbol}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="bg-gray-800/50 border border-gray-700 rounded-lg p-4 hover:border-gray-600 transition-all duration-300"
          >
            <div className="flex items-center justify-between mb-3">
              <div>
                <h3 className="text-white font-semibold">{asset.symbol}</h3>
                <p className="text-sm text-gray-400">{asset.name}</p>
              </div>
              <div className="text-right">
                <div className="text-lg font-bold text-white">${asset.price}</div>
                <div className={`text-sm flex items-center gap-1 ${
                  asset.change24h >= 0 ? 'text-green-400' : 'text-red-400'
                }`}>
                  {asset.change24h >= 0 ? (
                    <TrendingUp className="w-3 h-3" />
                  ) : (
                    <TrendingDown className="w-3 h-3" />
                  )}
                  {Math.abs(asset.change24h).toFixed(2)}%
                </div>
              </div>
            </div>

            <div className="space-y-3">
              {/* Allocation Bar */}
              <div>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-gray-400">Allocation</span>
                  <span className="text-white font-medium">{asset.allocation.toFixed(1)}%</span>
                </div>
                <div className="w-full bg-gray-700 rounded-full h-2">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${asset.allocation}%` }}
                    transition={{ delay: index * 0.1 + 0.2, duration: 0.8 }}
                    className="bg-gradient-to-r from-blue-500 to-purple-600 h-2 rounded-full"
                  />
                </div>
              </div>

              {/* Metrics Grid */}
              <div className="grid grid-cols-3 gap-3">
                <div className="text-center">
                  <div className={`text-lg font-bold ${getQuantumScoreColor(asset.quantumScore)}`}>
                    {asset.quantumScore}
                  </div>
                  <div className="text-xs text-gray-400">Quantum</div>
                </div>
                <div className="text-center">
                  <div className={`text-lg font-bold ${getSharpeRatioColor(asset.sharpeRatio)}`}>
                    {asset.sharpeRatio.toFixed(2)}
                  </div>
                  <div className="text-xs text-gray-400">Sharpe</div>
                </div>
                <div className="text-center">
                  <div className={`text-lg font-bold ${getESGScoreColor(asset.esgScore)}`}>
                    {asset.esgScore}
                  </div>
                  <div className="text-xs text-gray-400">ESG</div>
                </div>
              </div>

              {/* Volatility */}
              <div className="flex items-center justify-between text-sm">
                <span className="text-gray-400">Volatility</span>
                <span className="text-white">{(asset.volatility * 100).toFixed(1)}%</span>
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Summary Stats */}
      <div className="mt-6 pt-4 border-t border-gray-800">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center">
            <div className="text-2xl font-bold text-white">
              {portfolio.reduce((sum, asset) => sum + asset.quantumScore, 0) / portfolio.length}
            </div>
            <div className="text-sm text-gray-400">Avg Quantum Score</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-white">
              {(portfolio.reduce((sum, asset) => sum + asset.sharpeRatio, 0) / portfolio.length).toFixed(2)}
            </div>
            <div className="text-sm text-gray-400">Avg Sharpe Ratio</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-white">
              {portfolio.reduce((sum, asset) => sum + asset.esgScore, 0) / portfolio.length}
            </div>
            <div className="text-sm text-gray-400">Avg ESG Score</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-white">
              {portfolio.length}
            </div>
            <div className="text-sm text-gray-400">Assets</div>
          </div>
        </div>
      </div>
    </div>
  );
} 

import React, { useState } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { TrendingUp, TrendingDown, Star, Zap, Shield, Leaf } from 'lucide-react';
import { motion } from 'framer-motion';

// Mock portfolio data for demonstration
const mockPortfolio = [
  {
    symbol: 'AAPL',
    name: 'Apple Inc.',
    allocation: 15.2,
    price: 175.43,
    change24h: 2.34,
    quantumScore: 87.5,
    sharpeRatio: 1.45,
    volatility: 0.18,
    esgScore: 85,
  },
  {
    symbol: 'MSFT',
    name: 'Microsoft Corporation',
    allocation: 12.8,
    price: 378.85,
    change24h: -1.23,
    quantumScore: 92.1,
    sharpeRatio: 1.67,
    volatility: 0.22,
    esgScore: 88,
  },
  {
    symbol: 'GOOGL',
    name: 'Alphabet Inc.',
    allocation: 10.5,
    price: 142.56,
    change24h: 0.87,
    quantumScore: 89.3,
    sharpeRatio: 1.23,
    volatility: 0.25,
    esgScore: 82,
  },
  {
    symbol: 'TSLA',
    name: 'Tesla Inc.',
    allocation: 8.7,
    price: 248.42,
    change24h: 3.45,
    quantumScore: 94.2,
    sharpeRatio: 1.89,
    volatility: 0.35,
    esgScore: 95,
  },
  {
    symbol: 'NVDA',
    name: 'NVIDIA Corporation',
    allocation: 9.3,
    price: 485.09,
    change24h: -0.92,
    quantumScore: 96.8,
    sharpeRatio: 2.12,
    volatility: 0.28,
    esgScore: 78,
  },
  {
    symbol: 'AMZN',
    name: 'Amazon.com Inc.',
    allocation: 11.2,
    price: 145.24,
    change24h: 1.56,
    quantumScore: 85.7,
    sharpeRatio: 1.34,
    volatility: 0.20,
    esgScore: 80,
  },
];

export default function PortfolioAllocation() {
  const { appState } = useWebSocket();
  const [portfolio] = useState(mockPortfolio);
  const [sortBy, setSortBy] = useState<'allocation' | 'quantumScore' | 'sharpeRatio' | 'esgScore'>('allocation');
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc');

  const sortedPortfolio = [...portfolio].sort((a, b) => {
    const aValue = a[sortBy];
    const bValue = b[sortBy];
    return sortOrder === 'desc' ? bValue - aValue : aValue - bValue;
  });

  const totalAllocation = portfolio.reduce((sum, asset) => sum + asset.allocation, 0);

  const getQuantumScoreColor = (score: number) => {
    if (score >= 90) return 'text-green-400';
    if (score >= 80) return 'text-yellow-400';
    if (score >= 70) return 'text-orange-400';
    return 'text-red-400';
  };

  const getSharpeRatioColor = (ratio: number) => {
    if (ratio >= 1.5) return 'text-green-400';
    if (ratio >= 1.0) return 'text-yellow-400';
    return 'text-red-400';
  };

  const getESGScoreColor = (score: number) => {
    if (score >= 85) return 'text-green-400';
    if (score >= 70) return 'text-yellow-400';
    return 'text-red-400';
  };

  const handleSort = (column: typeof sortBy) => {
    if (sortBy === column) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(column);
      setSortOrder('desc');
    }
  };

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-green-400 to-emerald-500">
            <TrendingUp className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Portfolio Allocation</h2>
        </div>
        <div className="text-right">
          <div className="text-2xl font-bold text-white">${(1000000 * totalAllocation / 100).toLocaleString()}</div>
          <div className="text-sm text-gray-400">Total Portfolio Value</div>
        </div>
      </div>

      {/* Sort Controls */}
      <div className="flex gap-2 mb-4">
        {[
          { key: 'allocation', label: 'Allocation', icon: TrendingUp },
          { key: 'quantumScore', label: 'Quantum Score', icon: Zap },
          { key: 'sharpeRatio', label: 'Sharpe Ratio', icon: Star },
          { key: 'esgScore', label: 'ESG Score', icon: Leaf },
        ].map(({ key, label, icon: Icon }) => (
          <motion.button
            key={key}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => handleSort(key as typeof sortBy)}
            className={`flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-all duration-300 ${
              sortBy === key
                ? 'bg-gradient-to-r from-blue-500 to-purple-600 text-white'
                : 'bg-gray-800/50 text-gray-300 hover:bg-gray-700/50'
            }`}
          >
            <Icon className="w-4 h-4" />
            {label}
          </motion.button>
        ))}
      </div>

      {/* Portfolio Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-4">
        {sortedPortfolio.map((asset, index) => (
          <motion.div
            key={asset.symbol}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="bg-gray-800/50 border border-gray-700 rounded-lg p-4 hover:border-gray-600 transition-all duration-300"
          >
            <div className="flex items-center justify-between mb-3">
              <div>
                <h3 className="text-white font-semibold">{asset.symbol}</h3>
                <p className="text-sm text-gray-400">{asset.name}</p>
              </div>
              <div className="text-right">
                <div className="text-lg font-bold text-white">${asset.price}</div>
                <div className={`text-sm flex items-center gap-1 ${
                  asset.change24h >= 0 ? 'text-green-400' : 'text-red-400'
                }`}>
                  {asset.change24h >= 0 ? (
                    <TrendingUp className="w-3 h-3" />
                  ) : (
                    <TrendingDown className="w-3 h-3" />
                  )}
                  {Math.abs(asset.change24h).toFixed(2)}%
                </div>
              </div>
            </div>

            <div className="space-y-3">
              {/* Allocation Bar */}
              <div>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-gray-400">Allocation</span>
                  <span className="text-white font-medium">{asset.allocation.toFixed(1)}%</span>
                </div>
                <div className="w-full bg-gray-700 rounded-full h-2">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${asset.allocation}%` }}
                    transition={{ delay: index * 0.1 + 0.2, duration: 0.8 }}
                    className="bg-gradient-to-r from-blue-500 to-purple-600 h-2 rounded-full"
                  />
                </div>
              </div>

              {/* Metrics Grid */}
              <div className="grid grid-cols-3 gap-3">
                <div className="text-center">
                  <div className={`text-lg font-bold ${getQuantumScoreColor(asset.quantumScore)}`}>
                    {asset.quantumScore}
                  </div>
                  <div className="text-xs text-gray-400">Quantum</div>
                </div>
                <div className="text-center">
                  <div className={`text-lg font-bold ${getSharpeRatioColor(asset.sharpeRatio)}`}>
                    {asset.sharpeRatio.toFixed(2)}
                  </div>
                  <div className="text-xs text-gray-400">Sharpe</div>
                </div>
                <div className="text-center">
                  <div className={`text-lg font-bold ${getESGScoreColor(asset.esgScore)}`}>
                    {asset.esgScore}
                  </div>
                  <div className="text-xs text-gray-400">ESG</div>
                </div>
              </div>

              {/* Volatility */}
              <div className="flex items-center justify-between text-sm">
                <span className="text-gray-400">Volatility</span>
                <span className="text-white">{(asset.volatility * 100).toFixed(1)}%</span>
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Summary Stats */}
      <div className="mt-6 pt-4 border-t border-gray-800">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center">
            <div className="text-2xl font-bold text-white">
              {portfolio.reduce((sum, asset) => sum + asset.quantumScore, 0) / portfolio.length}
            </div>
            <div className="text-sm text-gray-400">Avg Quantum Score</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-white">
              {(portfolio.reduce((sum, asset) => sum + asset.sharpeRatio, 0) / portfolio.length).toFixed(2)}
            </div>
            <div className="text-sm text-gray-400">Avg Sharpe Ratio</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-white">
              {portfolio.reduce((sum, asset) => sum + asset.esgScore, 0) / portfolio.length}
            </div>
            <div className="text-sm text-gray-400">Avg ESG Score</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-white">
              {portfolio.length}
            </div>
            <div className="text-sm text-gray-400">Assets</div>
          </div>
        </div>
      </div>
    </div>
  );
} 