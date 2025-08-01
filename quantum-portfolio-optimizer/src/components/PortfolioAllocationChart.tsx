'use client';

import React, { useState, useRef, useCallback } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';
import { Download, RotateCcw, Save, TrendingUp, DollarSign, Percent } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import Draggable from 'react-draggable';

interface Asset {
  id: string;
  symbol: string;
  name: string;
  allocation: number;
  targetAllocation: number;
  price: number;
  change24h: number;
  quantumScore: number;
  sharpeRatio: number;
  volatility: number;
  esgScore: number;
  color: string;
  isDragging: boolean;
}

export default function PortfolioAllocationChart() {
  const { appState } = useWebSocket();
  const [assets, setAssets] = useState<Asset[]>([
    { id: '1', symbol: 'AAPL', name: 'Apple Inc.', allocation: 15.2, targetAllocation: 15.0, price: 175.43, change24h: 2.34, quantumScore: 87.5, sharpeRatio: 1.45, volatility: 0.18, esgScore: 85, color: '#3b82f6', isDragging: false },
    { id: '2', symbol: 'MSFT', name: 'Microsoft Corporation', allocation: 12.8, targetAllocation: 13.0, price: 378.85, change24h: -1.23, quantumScore: 92.1, sharpeRatio: 1.67, volatility: 0.22, esgScore: 88, color: '#10b981', isDragging: false },
    { id: '3', symbol: 'GOOGL', name: 'Alphabet Inc.', allocation: 10.5, targetAllocation: 10.0, price: 142.56, change24h: 0.87, quantumScore: 89.3, sharpeRatio: 1.23, volatility: 0.25, esgScore: 82, color: '#f59e0b', isDragging: false },
    { id: '4', symbol: 'TSLA', name: 'Tesla Inc.', allocation: 8.7, targetAllocation: 8.0, price: 248.42, change24h: 3.45, quantumScore: 94.2, sharpeRatio: 1.89, volatility: 0.35, esgScore: 95, color: '#ef4444', isDragging: false },
    { id: '5', symbol: 'NVDA', name: 'NVIDIA Corporation', allocation: 9.3, targetAllocation: 9.0, price: 485.09, change24h: -0.92, quantumScore: 96.8, sharpeRatio: 2.12, volatility: 0.28, esgScore: 78, color: '#8b5cf6', isDragging: false },
    { id: '6', symbol: 'AMZN', name: 'Amazon.com Inc.', allocation: 11.2, targetAllocation: 11.0, price: 145.24, change24h: 1.56, quantumScore: 85.7, sharpeRatio: 1.34, volatility: 0.20, esgScore: 80, color: '#06b6d4', isDragging: false },
  ]);

  const [isRebalancing, setIsRebalancing] = useState(false);
  const [showTargets, setShowTargets] = useState(false);
  const [selectedAsset, setSelectedAsset] = useState<string | null>(null);
  const chartRef = useRef<HTMLDivElement>(null);

  const totalAllocation = assets.reduce((sum, asset) => sum + asset.allocation, 0);
  const totalValue = 1000000; // $1M portfolio

  const chartData = assets.map(asset => ({
    name: asset.symbol,
    value: asset.allocation,
    color: asset.color,
    asset: asset,
  }));

  const handleDragStart = useCallback((assetId: string) => {
    setAssets(prev => prev.map(asset => 
      asset.id === assetId ? { ...asset, isDragging: true } : asset
    ));
    setSelectedAsset(assetId);
  }, []);

  const handleDragStop = useCallback((assetId: string, deltaX: number, deltaY: number) => {
    setAssets(prev => prev.map(asset => 
      asset.id === assetId ? { ...asset, isDragging: false } : asset
    ));
    setSelectedAsset(null);
    
    // Calculate allocation change based on drag distance
    const dragDistance = Math.sqrt(deltaX * deltaX + deltaY * deltaY);
    const allocationChange = (dragDistance / 100) * 0.5; // 0.5% per 100px
    
    // Update allocation (ensure it stays within bounds)
    setAssets(prev => prev.map(asset => {
      if (asset.id === assetId) {
        const newAllocation = Math.max(0, Math.min(50, asset.allocation + allocationChange));
        return { ...asset, allocation: newAllocation };
      }
      return asset;
    }));
  }, []);

  const handleAllocationChange = (assetId: string, newAllocation: number) => {
    setAssets(prev => prev.map(asset => 
      asset.id === assetId ? { ...asset, allocation: newAllocation } : asset
    ));
  };

  const normalizeAllocations = () => {
    const total = assets.reduce((sum, asset) => sum + asset.allocation, 0);
    if (Math.abs(total - 100) > 0.1) {
      setAssets(prev => prev.map(asset => ({
        ...asset,
        allocation: (asset.allocation / total) * 100
      })));
    }
  };

  const resetToTargets = () => {
    setAssets(prev => prev.map(asset => ({
      ...asset,
      allocation: asset.targetAllocation
    })));
  };

  const exportChart = () => {
    if (chartRef.current) {
      const canvas = document.createElement('canvas');
      const context = canvas.getContext('2d');
      if (context) {
        // Create a simple chart export
        canvas.width = 800;
        canvas.height = 600;
        context.fillStyle = '#1f2937';
        context.fillRect(0, 0, 800, 600);
        
        // Draw chart title
        context.fillStyle = '#ffffff';
        context.font = '24px Arial';
        context.fillText('Portfolio Allocation', 50, 50);
        
        // Draw allocations
        let currentAngle = 0;
        assets.forEach(asset => {
          const sliceAngle = (asset.allocation / 100) * 2 * Math.PI;
          context.beginPath();
          context.moveTo(400, 300);
          context.arc(400, 300, 150, currentAngle, currentAngle + sliceAngle);
          context.closePath();
          context.fillStyle = asset.color;
          context.fill();
          currentAngle += sliceAngle;
        });
        
        // Download the canvas
        canvas.toBlob((blob) => {
          if (blob) {
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'portfolio-allocation.png';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
          }
        });
      }
    }
  };

  const exportData = () => {
    const csvContent = [
      ['Symbol', 'Name', 'Allocation (%)', 'Target (%)', 'Value ($)', 'Quantum Score', 'Sharpe Ratio', 'ESG Score'],
      ...assets.map(asset => [
        asset.symbol,
        asset.name,
        asset.allocation.toFixed(2),
        asset.targetAllocation.toFixed(2),
        ((asset.allocation / 100) * totalValue).toLocaleString(),
        asset.quantumScore.toFixed(1),
        asset.sharpeRatio.toFixed(2),
        asset.esgScore.toString()
      ])
    ].map(row => row.join(',')).join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'portfolio-allocation.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const CustomTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      const asset = payload[0].payload.asset;
      return (
        <div className="bg-gray-800 border border-gray-700 rounded-lg p-4 shadow-lg">
          <div className="text-white font-semibold mb-2">{asset.name}</div>
          <div className="space-y-1 text-sm">
            <div className="text-gray-300">Allocation: <span className="text-white">{asset.allocation.toFixed(1)}%</span></div>
            <div className="text-gray-300">Value: <span className="text-white">${((asset.allocation / 100) * totalValue).toLocaleString()}</span></div>
            <div className="text-gray-300">Quantum Score: <span className="text-white">{asset.quantumScore}</span></div>
            <div className="text-gray-300">Sharpe Ratio: <span className="text-white">{asset.sharpeRatio}</span></div>
            <div className="text-gray-300">ESG Score: <span className="text-white">{asset.esgScore}</span></div>
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-green-400 to-emerald-500">
            <TrendingUp className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Interactive Portfolio Allocation</h2>
        </div>
        <div className="flex items-center gap-2">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={exportChart}
            className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50"
          >
            <Download className="w-4 h-4" />
          </motion.button>
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={exportData}
            className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50"
          >
            <Save className="w-4 h-4" />
          </motion.button>
        </div>
      </div>

      {/* Controls */}
      <div className="flex items-center gap-4 mb-6">
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={normalizeAllocations}
          className="px-4 py-2 bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-lg font-medium hover:from-blue-600 hover:to-purple-700"
        >
          Normalize Allocations
        </motion.button>
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={resetToTargets}
          className="px-4 py-2 bg-gray-800/50 text-gray-300 rounded-lg font-medium hover:bg-gray-700/50"
        >
          <RotateCcw className="w-4 h-4 inline mr-2" />
          Reset to Targets
        </motion.button>
        <label className="flex items-center gap-2 text-sm text-gray-400">
          <input
            type="checkbox"
            checked={showTargets}
            onChange={(e) => setShowTargets(e.target.checked)}
            className="rounded"
          />
          Show Target Allocations
        </label>
      </div>

      {/* Chart and Controls */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Interactive Chart */}
        <div ref={chartRef} className="relative">
          <ResponsiveContainer width="100%" height={400}>
            <PieChart>
              <Pie
                data={chartData}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={120}
                paddingAngle={5}
                dataKey="value"
                animationDuration={1000}
              >
                {chartData.map((entry, index) => (
                  <Cell 
                    key={`cell-${index}`} 
                    fill={entry.color}
                    className="hover:opacity-80 transition-opacity cursor-pointer"
                  />
                ))}
              </Pie>
              <Tooltip content={<CustomTooltip />} />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Interactive Allocation Controls */}
        <div className="space-y-4">
          <div className="bg-gray-800/30 rounded-lg p-4">
            <h3 className="text-white font-medium mb-4">Drag to Rebalance</h3>
            <div className="space-y-3">
              {assets.map((asset) => (
                <Draggable
                  key={asset.id}
                  axis="x"
                  bounds="parent"
                  onStart={() => handleDragStart(asset.id)}
                  onStop={(e, data) => handleDragStop(asset.id, data.deltaX, data.deltaY)}
                >
                  <motion.div
                    className={`bg-gray-700/50 border border-gray-600 rounded-lg p-3 cursor-move ${
                      asset.isDragging ? 'ring-2 ring-blue-400' : ''
                    } ${selectedAsset === asset.id ? 'ring-2 ring-green-400' : ''}`}
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center gap-2">
                        <div 
                          className="w-4 h-4 rounded-full" 
                          style={{ backgroundColor: asset.color }}
                        />
                        <span className="text-white font-medium">{asset.symbol}</span>
                      </div>
                      <div className="text-right">
                        <div className="text-lg font-bold text-white">
                          {asset.allocation.toFixed(1)}%
                        </div>
                        <div className="text-sm text-gray-400">
                          ${((asset.allocation / 100) * totalValue).toLocaleString()}
                        </div>
                      </div>
                    </div>
                    
                    {/* Allocation Bar */}
                    <div className="w-full bg-gray-600 rounded-full h-2 mb-2">
                      <motion.div
                        initial={{ width: 0 }}
                        animate={{ width: `${asset.allocation}%` }}
                        transition={{ duration: 0.5 }}
                        className="h-2 rounded-full"
                        style={{ backgroundColor: asset.color }}
                      />
                    </div>

                    {/* Target vs Current */}
                    {showTargets && (
                      <div className="flex justify-between text-xs text-gray-400">
                        <span>Target: {asset.targetAllocation.toFixed(1)}%</span>
                        <span>Diff: {(asset.allocation - asset.targetAllocation).toFixed(1)}%</span>
                      </div>
                    )}

                    {/* Manual Input */}
                    <div className="flex items-center gap-2 mt-2">
                      <input
                        type="number"
                        value={asset.allocation.toFixed(1)}
                        onChange={(e) => handleAllocationChange(asset.id, parseFloat(e.target.value) || 0)}
                        className="w-16 px-2 py-1 text-sm bg-gray-600 border border-gray-500 rounded text-white"
                        min="0"
                        max="100"
                        step="0.1"
                      />
                      <span className="text-xs text-gray-400">%</span>
                    </div>
                  </motion.div>
                </Draggable>
              ))}
            </div>
          </div>

          {/* Summary Stats */}
          <div className="bg-gray-800/30 rounded-lg p-4">
            <h3 className="text-white font-medium mb-4">Portfolio Summary</h3>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <div className="text-sm text-gray-400">Total Allocation</div>
                <div className="text-2xl font-bold text-white">{totalAllocation.toFixed(1)}%</div>
              </div>
              <div>
                <div className="text-sm text-gray-400">Total Value</div>
                <div className="text-2xl font-bold text-white">${totalValue.toLocaleString()}</div>
              </div>
              <div>
                <div className="text-sm text-gray-400">Avg Quantum Score</div>
                <div className="text-lg font-bold text-white">
                  {(assets.reduce((sum, asset) => sum + asset.quantumScore, 0) / assets.length).toFixed(1)}
                </div>
              </div>
              <div>
                <div className="text-sm text-gray-400">Avg Sharpe Ratio</div>
                <div className="text-lg font-bold text-white">
                  {(assets.reduce((sum, asset) => sum + asset.sharpeRatio, 0) / assets.length).toFixed(2)}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Rebalancing Status */}
      <div className="mt-6 p-4 bg-gray-800/30 rounded-lg">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-white font-medium mb-1">Rebalancing Status</h3>
            <p className="text-sm text-gray-300">
              {Math.abs(totalAllocation - 100) < 0.1 
                ? 'Portfolio is balanced' 
                : `Portfolio needs rebalancing (${(totalAllocation - 100).toFixed(1)}% deviation)`
              }
            </p>
          </div>
          <div className="text-right">
            <div className={`text-sm ${Math.abs(totalAllocation - 100) < 0.1 ? 'text-green-400' : 'text-yellow-400'}`}>
              {Math.abs(totalAllocation - 100) < 0.1 ? '✓ Balanced' : '⚠ Needs Attention'}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
} 

import React, { useState, useRef, useCallback } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';
import { Download, RotateCcw, Save, TrendingUp, DollarSign, Percent } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import Draggable from 'react-draggable';

interface Asset {
  id: string;
  symbol: string;
  name: string;
  allocation: number;
  targetAllocation: number;
  price: number;
  change24h: number;
  quantumScore: number;
  sharpeRatio: number;
  volatility: number;
  esgScore: number;
  color: string;
  isDragging: boolean;
}

export default function PortfolioAllocationChart() {
  const { appState } = useWebSocket();
  const [assets, setAssets] = useState<Asset[]>([
    { id: '1', symbol: 'AAPL', name: 'Apple Inc.', allocation: 15.2, targetAllocation: 15.0, price: 175.43, change24h: 2.34, quantumScore: 87.5, sharpeRatio: 1.45, volatility: 0.18, esgScore: 85, color: '#3b82f6', isDragging: false },
    { id: '2', symbol: 'MSFT', name: 'Microsoft Corporation', allocation: 12.8, targetAllocation: 13.0, price: 378.85, change24h: -1.23, quantumScore: 92.1, sharpeRatio: 1.67, volatility: 0.22, esgScore: 88, color: '#10b981', isDragging: false },
    { id: '3', symbol: 'GOOGL', name: 'Alphabet Inc.', allocation: 10.5, targetAllocation: 10.0, price: 142.56, change24h: 0.87, quantumScore: 89.3, sharpeRatio: 1.23, volatility: 0.25, esgScore: 82, color: '#f59e0b', isDragging: false },
    { id: '4', symbol: 'TSLA', name: 'Tesla Inc.', allocation: 8.7, targetAllocation: 8.0, price: 248.42, change24h: 3.45, quantumScore: 94.2, sharpeRatio: 1.89, volatility: 0.35, esgScore: 95, color: '#ef4444', isDragging: false },
    { id: '5', symbol: 'NVDA', name: 'NVIDIA Corporation', allocation: 9.3, targetAllocation: 9.0, price: 485.09, change24h: -0.92, quantumScore: 96.8, sharpeRatio: 2.12, volatility: 0.28, esgScore: 78, color: '#8b5cf6', isDragging: false },
    { id: '6', symbol: 'AMZN', name: 'Amazon.com Inc.', allocation: 11.2, targetAllocation: 11.0, price: 145.24, change24h: 1.56, quantumScore: 85.7, sharpeRatio: 1.34, volatility: 0.20, esgScore: 80, color: '#06b6d4', isDragging: false },
  ]);

  const [isRebalancing, setIsRebalancing] = useState(false);
  const [showTargets, setShowTargets] = useState(false);
  const [selectedAsset, setSelectedAsset] = useState<string | null>(null);
  const chartRef = useRef<HTMLDivElement>(null);

  const totalAllocation = assets.reduce((sum, asset) => sum + asset.allocation, 0);
  const totalValue = 1000000; // $1M portfolio

  const chartData = assets.map(asset => ({
    name: asset.symbol,
    value: asset.allocation,
    color: asset.color,
    asset: asset,
  }));

  const handleDragStart = useCallback((assetId: string) => {
    setAssets(prev => prev.map(asset => 
      asset.id === assetId ? { ...asset, isDragging: true } : asset
    ));
    setSelectedAsset(assetId);
  }, []);

  const handleDragStop = useCallback((assetId: string, deltaX: number, deltaY: number) => {
    setAssets(prev => prev.map(asset => 
      asset.id === assetId ? { ...asset, isDragging: false } : asset
    ));
    setSelectedAsset(null);
    
    // Calculate allocation change based on drag distance
    const dragDistance = Math.sqrt(deltaX * deltaX + deltaY * deltaY);
    const allocationChange = (dragDistance / 100) * 0.5; // 0.5% per 100px
    
    // Update allocation (ensure it stays within bounds)
    setAssets(prev => prev.map(asset => {
      if (asset.id === assetId) {
        const newAllocation = Math.max(0, Math.min(50, asset.allocation + allocationChange));
        return { ...asset, allocation: newAllocation };
      }
      return asset;
    }));
  }, []);

  const handleAllocationChange = (assetId: string, newAllocation: number) => {
    setAssets(prev => prev.map(asset => 
      asset.id === assetId ? { ...asset, allocation: newAllocation } : asset
    ));
  };

  const normalizeAllocations = () => {
    const total = assets.reduce((sum, asset) => sum + asset.allocation, 0);
    if (Math.abs(total - 100) > 0.1) {
      setAssets(prev => prev.map(asset => ({
        ...asset,
        allocation: (asset.allocation / total) * 100
      })));
    }
  };

  const resetToTargets = () => {
    setAssets(prev => prev.map(asset => ({
      ...asset,
      allocation: asset.targetAllocation
    })));
  };

  const exportChart = () => {
    if (chartRef.current) {
      const canvas = document.createElement('canvas');
      const context = canvas.getContext('2d');
      if (context) {
        // Create a simple chart export
        canvas.width = 800;
        canvas.height = 600;
        context.fillStyle = '#1f2937';
        context.fillRect(0, 0, 800, 600);
        
        // Draw chart title
        context.fillStyle = '#ffffff';
        context.font = '24px Arial';
        context.fillText('Portfolio Allocation', 50, 50);
        
        // Draw allocations
        let currentAngle = 0;
        assets.forEach(asset => {
          const sliceAngle = (asset.allocation / 100) * 2 * Math.PI;
          context.beginPath();
          context.moveTo(400, 300);
          context.arc(400, 300, 150, currentAngle, currentAngle + sliceAngle);
          context.closePath();
          context.fillStyle = asset.color;
          context.fill();
          currentAngle += sliceAngle;
        });
        
        // Download the canvas
        canvas.toBlob((blob) => {
          if (blob) {
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'portfolio-allocation.png';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
          }
        });
      }
    }
  };

  const exportData = () => {
    const csvContent = [
      ['Symbol', 'Name', 'Allocation (%)', 'Target (%)', 'Value ($)', 'Quantum Score', 'Sharpe Ratio', 'ESG Score'],
      ...assets.map(asset => [
        asset.symbol,
        asset.name,
        asset.allocation.toFixed(2),
        asset.targetAllocation.toFixed(2),
        ((asset.allocation / 100) * totalValue).toLocaleString(),
        asset.quantumScore.toFixed(1),
        asset.sharpeRatio.toFixed(2),
        asset.esgScore.toString()
      ])
    ].map(row => row.join(',')).join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'portfolio-allocation.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const CustomTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      const asset = payload[0].payload.asset;
      return (
        <div className="bg-gray-800 border border-gray-700 rounded-lg p-4 shadow-lg">
          <div className="text-white font-semibold mb-2">{asset.name}</div>
          <div className="space-y-1 text-sm">
            <div className="text-gray-300">Allocation: <span className="text-white">{asset.allocation.toFixed(1)}%</span></div>
            <div className="text-gray-300">Value: <span className="text-white">${((asset.allocation / 100) * totalValue).toLocaleString()}</span></div>
            <div className="text-gray-300">Quantum Score: <span className="text-white">{asset.quantumScore}</span></div>
            <div className="text-gray-300">Sharpe Ratio: <span className="text-white">{asset.sharpeRatio}</span></div>
            <div className="text-gray-300">ESG Score: <span className="text-white">{asset.esgScore}</span></div>
          </div>
        </div>
      );
    }
    return null;
  };

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-green-400 to-emerald-500">
            <TrendingUp className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Interactive Portfolio Allocation</h2>
        </div>
        <div className="flex items-center gap-2">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={exportChart}
            className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50"
          >
            <Download className="w-4 h-4" />
          </motion.button>
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={exportData}
            className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50"
          >
            <Save className="w-4 h-4" />
          </motion.button>
        </div>
      </div>

      {/* Controls */}
      <div className="flex items-center gap-4 mb-6">
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={normalizeAllocations}
          className="px-4 py-2 bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-lg font-medium hover:from-blue-600 hover:to-purple-700"
        >
          Normalize Allocations
        </motion.button>
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={resetToTargets}
          className="px-4 py-2 bg-gray-800/50 text-gray-300 rounded-lg font-medium hover:bg-gray-700/50"
        >
          <RotateCcw className="w-4 h-4 inline mr-2" />
          Reset to Targets
        </motion.button>
        <label className="flex items-center gap-2 text-sm text-gray-400">
          <input
            type="checkbox"
            checked={showTargets}
            onChange={(e) => setShowTargets(e.target.checked)}
            className="rounded"
          />
          Show Target Allocations
        </label>
      </div>

      {/* Chart and Controls */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Interactive Chart */}
        <div ref={chartRef} className="relative">
          <ResponsiveContainer width="100%" height={400}>
            <PieChart>
              <Pie
                data={chartData}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={120}
                paddingAngle={5}
                dataKey="value"
                animationDuration={1000}
              >
                {chartData.map((entry, index) => (
                  <Cell 
                    key={`cell-${index}`} 
                    fill={entry.color}
                    className="hover:opacity-80 transition-opacity cursor-pointer"
                  />
                ))}
              </Pie>
              <Tooltip content={<CustomTooltip />} />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>

        {/* Interactive Allocation Controls */}
        <div className="space-y-4">
          <div className="bg-gray-800/30 rounded-lg p-4">
            <h3 className="text-white font-medium mb-4">Drag to Rebalance</h3>
            <div className="space-y-3">
              {assets.map((asset) => (
                <Draggable
                  key={asset.id}
                  axis="x"
                  bounds="parent"
                  onStart={() => handleDragStart(asset.id)}
                  onStop={(e, data) => handleDragStop(asset.id, data.deltaX, data.deltaY)}
                >
                  <motion.div
                    className={`bg-gray-700/50 border border-gray-600 rounded-lg p-3 cursor-move ${
                      asset.isDragging ? 'ring-2 ring-blue-400' : ''
                    } ${selectedAsset === asset.id ? 'ring-2 ring-green-400' : ''}`}
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                  >
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center gap-2">
                        <div 
                          className="w-4 h-4 rounded-full" 
                          style={{ backgroundColor: asset.color }}
                        />
                        <span className="text-white font-medium">{asset.symbol}</span>
                      </div>
                      <div className="text-right">
                        <div className="text-lg font-bold text-white">
                          {asset.allocation.toFixed(1)}%
                        </div>
                        <div className="text-sm text-gray-400">
                          ${((asset.allocation / 100) * totalValue).toLocaleString()}
                        </div>
                      </div>
                    </div>
                    
                    {/* Allocation Bar */}
                    <div className="w-full bg-gray-600 rounded-full h-2 mb-2">
                      <motion.div
                        initial={{ width: 0 }}
                        animate={{ width: `${asset.allocation}%` }}
                        transition={{ duration: 0.5 }}
                        className="h-2 rounded-full"
                        style={{ backgroundColor: asset.color }}
                      />
                    </div>

                    {/* Target vs Current */}
                    {showTargets && (
                      <div className="flex justify-between text-xs text-gray-400">
                        <span>Target: {asset.targetAllocation.toFixed(1)}%</span>
                        <span>Diff: {(asset.allocation - asset.targetAllocation).toFixed(1)}%</span>
                      </div>
                    )}

                    {/* Manual Input */}
                    <div className="flex items-center gap-2 mt-2">
                      <input
                        type="number"
                        value={asset.allocation.toFixed(1)}
                        onChange={(e) => handleAllocationChange(asset.id, parseFloat(e.target.value) || 0)}
                        className="w-16 px-2 py-1 text-sm bg-gray-600 border border-gray-500 rounded text-white"
                        min="0"
                        max="100"
                        step="0.1"
                      />
                      <span className="text-xs text-gray-400">%</span>
                    </div>
                  </motion.div>
                </Draggable>
              ))}
            </div>
          </div>

          {/* Summary Stats */}
          <div className="bg-gray-800/30 rounded-lg p-4">
            <h3 className="text-white font-medium mb-4">Portfolio Summary</h3>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <div className="text-sm text-gray-400">Total Allocation</div>
                <div className="text-2xl font-bold text-white">{totalAllocation.toFixed(1)}%</div>
              </div>
              <div>
                <div className="text-sm text-gray-400">Total Value</div>
                <div className="text-2xl font-bold text-white">${totalValue.toLocaleString()}</div>
              </div>
              <div>
                <div className="text-sm text-gray-400">Avg Quantum Score</div>
                <div className="text-lg font-bold text-white">
                  {(assets.reduce((sum, asset) => sum + asset.quantumScore, 0) / assets.length).toFixed(1)}
                </div>
              </div>
              <div>
                <div className="text-sm text-gray-400">Avg Sharpe Ratio</div>
                <div className="text-lg font-bold text-white">
                  {(assets.reduce((sum, asset) => sum + asset.sharpeRatio, 0) / assets.length).toFixed(2)}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Rebalancing Status */}
      <div className="mt-6 p-4 bg-gray-800/30 rounded-lg">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-white font-medium mb-1">Rebalancing Status</h3>
            <p className="text-sm text-gray-300">
              {Math.abs(totalAllocation - 100) < 0.1 
                ? 'Portfolio is balanced' 
                : `Portfolio needs rebalancing (${(totalAllocation - 100).toFixed(1)}% deviation)`
              }
            </p>
          </div>
          <div className="text-right">
            <div className={`text-sm ${Math.abs(totalAllocation - 100) < 0.1 ? 'text-green-400' : 'text-yellow-400'}`}>
              {Math.abs(totalAllocation - 100) < 0.1 ? '✓ Balanced' : '⚠ Needs Attention'}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
} 