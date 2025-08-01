'use client';

import React from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { TrendingUp, TrendingDown, BarChart3, Target, Shield, Zap } from 'lucide-react';
import { motion } from 'framer-motion';
import { LineChart, Line, AreaChart, Area, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

// Mock data for charts
const performanceData = [
  { month: 'Jan', return: 2.1, benchmark: 1.8, quantum: 2.5 },
  { month: 'Feb', return: 1.8, benchmark: 1.5, quantum: 2.2 },
  { month: 'Mar', return: 3.2, benchmark: 2.8, quantum: 3.8 },
  { month: 'Apr', return: 2.5, benchmark: 2.1, quantum: 3.1 },
  { month: 'May', return: 1.9, benchmark: 1.6, quantum: 2.4 },
  { month: 'Jun', return: 4.1, benchmark: 3.5, quantum: 4.8 },
];

const riskMetricsData = [
  { metric: 'Volatility', value: 12.5, target: 15.0, color: '#3b82f6' },
  { metric: 'Sharpe Ratio', value: 1.67, target: 1.2, color: '#10b981' },
  { metric: 'Max Drawdown', value: 8.2, target: 12.0, color: '#ef4444' },
  { metric: 'Beta', value: 0.85, target: 1.0, color: '#f59e0b' },
  { metric: 'Alpha', value: 2.1, target: 0.0, color: '#8b5cf6' },
  { metric: 'Information Ratio', value: 1.23, target: 0.8, color: '#06b6d4' },
];

const allocationData = [
  { name: 'Technology', value: 35, color: '#3b82f6' },
  { name: 'Healthcare', value: 20, color: '#10b981' },
  { name: 'Financials', value: 15, color: '#f59e0b' },
  { name: 'Consumer', value: 12, color: '#ef4444' },
  { name: 'Energy', value: 8, color: '#8b5cf6' },
  { name: 'Other', value: 10, color: '#06b6d4' },
];

export default function MetricsDisplay() {
  const { appState } = useWebSocket();
  const { metrics } = appState;

  const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value);
  };

  const formatPercentage = (value: number) => {
    return `${value > 0 ? '+' : ''}${value.toFixed(2)}%`;
  };

  const getMetricColor = (value: number, target: number, isHigherBetter = true) => {
    if (isHigherBetter) {
      return value >= target ? 'text-green-400' : 'text-red-400';
    } else {
      return value <= target ? 'text-green-400' : 'text-red-400';
    }
  };

  const getMetricIcon = (value: number, target: number, isHigherBetter = true) => {
    if (isHigherBetter) {
      return value >= target ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />;
    } else {
      return value <= target ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />;
    }
  };

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-purple-400 to-pink-500">
            <BarChart3 className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Portfolio Metrics</h2>
        </div>
        <div className="text-sm text-gray-400">
          Real-time updates
        </div>
      </div>

      {/* Key Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="text-sm text-gray-400">Total Value</div>
            <Target className="w-4 h-4 text-blue-400" />
          </div>
          <div className="text-2xl font-bold text-white">{formatCurrency(metrics.totalValue)}</div>
          <div className={`text-sm flex items-center gap-1 ${metrics.totalReturn >= 0 ? 'text-green-400' : 'text-red-400'}`}>
            {getMetricIcon(metrics.totalReturn, 0)}
            {formatPercentage(metrics.totalReturn)}
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="text-sm text-gray-400">Sharpe Ratio</div>
            <Shield className="w-4 h-4 text-green-400" />
          </div>
          <div className="text-2xl font-bold text-white">{metrics.sharpeRatio.toFixed(2)}</div>
          <div className={`text-sm flex items-center gap-1 ${getMetricColor(metrics.sharpeRatio, 1.2)}`}>
            {getMetricIcon(metrics.sharpeRatio, 1.2)}
            vs 1.2 target
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="text-sm text-gray-400">Max Drawdown</div>
            <TrendingDown className="w-4 h-4 text-red-400" />
          </div>
          <div className="text-2xl font-bold text-white">{formatPercentage(metrics.maxDrawdown)}</div>
          <div className={`text-sm flex items-center gap-1 ${getMetricColor(metrics.maxDrawdown, 15, false)}`}>
            {getMetricIcon(metrics.maxDrawdown, 15, false)}
            vs 15% limit
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="text-sm text-gray-400">Quantum Enhancement</div>
            <Zap className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-2xl font-bold text-white">{formatPercentage(metrics.quantumEnhancement)}</div>
          <div className="text-sm text-purple-400 flex items-center gap-1">
            <TrendingUp className="w-4 h-4" />
            vs classical
          </div>
        </motion.div>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        {/* Performance Chart */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.5 }}
          className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
        >
          <h3 className="text-white font-medium mb-4">Performance vs Benchmark</h3>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={performanceData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="month" stroke="#9ca3af" />
              <YAxis stroke="#9ca3af" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1f2937',
                  border: '1px solid #374151',
                  borderRadius: '8px',
                }}
              />
              <Line type="monotone" dataKey="return" stroke="#3b82f6" strokeWidth={2} />
              <Line type="monotone" dataKey="benchmark" stroke="#6b7280" strokeWidth={2} />
              <Line type="monotone" dataKey="quantum" stroke="#8b5cf6" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </motion.div>

        {/* Risk Metrics Chart */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.6 }}
          className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
        >
          <h3 className="text-white font-medium mb-4">Risk Metrics</h3>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={riskMetricsData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="metric" stroke="#9ca3af" />
              <YAxis stroke="#9ca3af" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1f2937',
                  border: '1px solid #374151',
                  borderRadius: '8px',
                }}
              />
              <Bar dataKey="value" fill="#3b82f6" />
            </BarChart>
          </ResponsiveContainer>
        </motion.div>
      </div>

      {/* Allocation Chart */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.7 }}
        className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
      >
        <h3 className="text-white font-medium mb-4">Sector Allocation</h3>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie
                data={allocationData}
                cx="50%"
                cy="50%"
                innerRadius={40}
                outerRadius={80}
                paddingAngle={5}
                dataKey="value"
              >
                {allocationData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1f2937',
                  border: '1px solid #374151',
                  borderRadius: '8px',
                }}
              />
            </PieChart>
          </ResponsiveContainer>
          
          <div className="space-y-2">
            {allocationData.map((item, index) => (
              <div key={index} className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full" style={{ backgroundColor: item.color }} />
                  <span className="text-white text-sm">{item.name}</span>
                </div>
                <span className="text-gray-400 text-sm">{item.value}%</span>
              </div>
            ))}
          </div>
        </div>
      </motion.div>

      {/* Additional Metrics */}
      <div className="mt-6 grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-gray-800/30 rounded-lg p-3">
          <div className="text-sm text-gray-400">Beta</div>
          <div className="text-lg font-bold text-white">{metrics.beta.toFixed(2)}</div>
        </div>
        <div className="bg-gray-800/30 rounded-lg p-3">
          <div className="text-sm text-gray-400">Alpha</div>
          <div className="text-lg font-bold text-white">{formatPercentage(metrics.alpha)}</div>
        </div>
        <div className="bg-gray-800/30 rounded-lg p-3">
          <div className="text-sm text-gray-400">Information Ratio</div>
          <div className="text-lg font-bold text-white">{metrics.informationRatio.toFixed(2)}</div>
        </div>
      </div>
    </div>
  );
} 

import React from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { TrendingUp, TrendingDown, BarChart3, Target, Shield, Zap } from 'lucide-react';
import { motion } from 'framer-motion';
import { LineChart, Line, AreaChart, Area, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

// Mock data for charts
const performanceData = [
  { month: 'Jan', return: 2.1, benchmark: 1.8, quantum: 2.5 },
  { month: 'Feb', return: 1.8, benchmark: 1.5, quantum: 2.2 },
  { month: 'Mar', return: 3.2, benchmark: 2.8, quantum: 3.8 },
  { month: 'Apr', return: 2.5, benchmark: 2.1, quantum: 3.1 },
  { month: 'May', return: 1.9, benchmark: 1.6, quantum: 2.4 },
  { month: 'Jun', return: 4.1, benchmark: 3.5, quantum: 4.8 },
];

const riskMetricsData = [
  { metric: 'Volatility', value: 12.5, target: 15.0, color: '#3b82f6' },
  { metric: 'Sharpe Ratio', value: 1.67, target: 1.2, color: '#10b981' },
  { metric: 'Max Drawdown', value: 8.2, target: 12.0, color: '#ef4444' },
  { metric: 'Beta', value: 0.85, target: 1.0, color: '#f59e0b' },
  { metric: 'Alpha', value: 2.1, target: 0.0, color: '#8b5cf6' },
  { metric: 'Information Ratio', value: 1.23, target: 0.8, color: '#06b6d4' },
];

const allocationData = [
  { name: 'Technology', value: 35, color: '#3b82f6' },
  { name: 'Healthcare', value: 20, color: '#10b981' },
  { name: 'Financials', value: 15, color: '#f59e0b' },
  { name: 'Consumer', value: 12, color: '#ef4444' },
  { name: 'Energy', value: 8, color: '#8b5cf6' },
  { name: 'Other', value: 10, color: '#06b6d4' },
];

export default function MetricsDisplay() {
  const { appState } = useWebSocket();
  const { metrics } = appState;

  const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(value);
  };

  const formatPercentage = (value: number) => {
    return `${value > 0 ? '+' : ''}${value.toFixed(2)}%`;
  };

  const getMetricColor = (value: number, target: number, isHigherBetter = true) => {
    if (isHigherBetter) {
      return value >= target ? 'text-green-400' : 'text-red-400';
    } else {
      return value <= target ? 'text-green-400' : 'text-red-400';
    }
  };

  const getMetricIcon = (value: number, target: number, isHigherBetter = true) => {
    if (isHigherBetter) {
      return value >= target ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />;
    } else {
      return value <= target ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />;
    }
  };

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-purple-400 to-pink-500">
            <BarChart3 className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Portfolio Metrics</h2>
        </div>
        <div className="text-sm text-gray-400">
          Real-time updates
        </div>
      </div>

      {/* Key Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="text-sm text-gray-400">Total Value</div>
            <Target className="w-4 h-4 text-blue-400" />
          </div>
          <div className="text-2xl font-bold text-white">{formatCurrency(metrics.totalValue)}</div>
          <div className={`text-sm flex items-center gap-1 ${metrics.totalReturn >= 0 ? 'text-green-400' : 'text-red-400'}`}>
            {getMetricIcon(metrics.totalReturn, 0)}
            {formatPercentage(metrics.totalReturn)}
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="text-sm text-gray-400">Sharpe Ratio</div>
            <Shield className="w-4 h-4 text-green-400" />
          </div>
          <div className="text-2xl font-bold text-white">{metrics.sharpeRatio.toFixed(2)}</div>
          <div className={`text-sm flex items-center gap-1 ${getMetricColor(metrics.sharpeRatio, 1.2)}`}>
            {getMetricIcon(metrics.sharpeRatio, 1.2)}
            vs 1.2 target
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="text-sm text-gray-400">Max Drawdown</div>
            <TrendingDown className="w-4 h-4 text-red-400" />
          </div>
          <div className="text-2xl font-bold text-white">{formatPercentage(metrics.maxDrawdown)}</div>
          <div className={`text-sm flex items-center gap-1 ${getMetricColor(metrics.maxDrawdown, 15, false)}`}>
            {getMetricIcon(metrics.maxDrawdown, 15, false)}
            vs 15% limit
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
        >
          <div className="flex items-center justify-between mb-2">
            <div className="text-sm text-gray-400">Quantum Enhancement</div>
            <Zap className="w-4 h-4 text-purple-400" />
          </div>
          <div className="text-2xl font-bold text-white">{formatPercentage(metrics.quantumEnhancement)}</div>
          <div className="text-sm text-purple-400 flex items-center gap-1">
            <TrendingUp className="w-4 h-4" />
            vs classical
          </div>
        </motion.div>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        {/* Performance Chart */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.5 }}
          className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
        >
          <h3 className="text-white font-medium mb-4">Performance vs Benchmark</h3>
          <ResponsiveContainer width="100%" height={200}>
            <LineChart data={performanceData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="month" stroke="#9ca3af" />
              <YAxis stroke="#9ca3af" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1f2937',
                  border: '1px solid #374151',
                  borderRadius: '8px',
                }}
              />
              <Line type="monotone" dataKey="return" stroke="#3b82f6" strokeWidth={2} />
              <Line type="monotone" dataKey="benchmark" stroke="#6b7280" strokeWidth={2} />
              <Line type="monotone" dataKey="quantum" stroke="#8b5cf6" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </motion.div>

        {/* Risk Metrics Chart */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.6 }}
          className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
        >
          <h3 className="text-white font-medium mb-4">Risk Metrics</h3>
          <ResponsiveContainer width="100%" height={200}>
            <BarChart data={riskMetricsData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="metric" stroke="#9ca3af" />
              <YAxis stroke="#9ca3af" />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1f2937',
                  border: '1px solid #374151',
                  borderRadius: '8px',
                }}
              />
              <Bar dataKey="value" fill="#3b82f6" />
            </BarChart>
          </ResponsiveContainer>
        </motion.div>
      </div>

      {/* Allocation Chart */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.7 }}
        className="bg-gray-800/50 border border-gray-700 rounded-lg p-4"
      >
        <h3 className="text-white font-medium mb-4">Sector Allocation</h3>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <ResponsiveContainer width="100%" height={200}>
            <PieChart>
              <Pie
                data={allocationData}
                cx="50%"
                cy="50%"
                innerRadius={40}
                outerRadius={80}
                paddingAngle={5}
                dataKey="value"
              >
                {allocationData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1f2937',
                  border: '1px solid #374151',
                  borderRadius: '8px',
                }}
              />
            </PieChart>
          </ResponsiveContainer>
          
          <div className="space-y-2">
            {allocationData.map((item, index) => (
              <div key={index} className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <div className="w-3 h-3 rounded-full" style={{ backgroundColor: item.color }} />
                  <span className="text-white text-sm">{item.name}</span>
                </div>
                <span className="text-gray-400 text-sm">{item.value}%</span>
              </div>
            ))}
          </div>
        </div>
      </motion.div>

      {/* Additional Metrics */}
      <div className="mt-6 grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-gray-800/30 rounded-lg p-3">
          <div className="text-sm text-gray-400">Beta</div>
          <div className="text-lg font-bold text-white">{metrics.beta.toFixed(2)}</div>
        </div>
        <div className="bg-gray-800/30 rounded-lg p-3">
          <div className="text-sm text-gray-400">Alpha</div>
          <div className="text-lg font-bold text-white">{formatPercentage(metrics.alpha)}</div>
        </div>
        <div className="bg-gray-800/30 rounded-lg p-3">
          <div className="text-sm text-gray-400">Information Ratio</div>
          <div className="text-lg font-bold text-white">{metrics.informationRatio.toFixed(2)}</div>
        </div>
      </div>
    </div>
  );
} 