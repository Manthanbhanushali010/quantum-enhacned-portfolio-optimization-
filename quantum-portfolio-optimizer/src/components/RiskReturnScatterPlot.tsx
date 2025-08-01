'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend, ReferenceLine, ReferenceArea } from 'recharts';
import { TrendingUp, Zap, Target, Download, Filter, Maximize2 } from 'lucide-react';
import { motion } from 'framer-motion';
import * as d3 from 'd3';

interface PortfolioPoint {
  id: string;
  risk: number;
  return: number;
  sharpeRatio: number;
  allocation: string;
  type: 'classical' | 'quantum' | 'current' | 'target';
  quantumEnhancement: number;
  esgScore: number;
  volatility: number;
  maxDrawdown: number;
  color: string;
  size: number;
}

export default function RiskReturnScatterPlot() {
  const { appState } = useWebSocket();
  const [portfolioPoints, setPortfolioPoints] = useState<PortfolioPoint[]>([]);
  const [selectedPoint, setSelectedPoint] = useState<PortfolioPoint | null>(null);
  const [showEfficientFrontier, setShowEfficientFrontier] = useState(true);
  const [showQuantumEnhancement, setShowQuantumEnhancement] = useState(true);
  const [filterType, setFilterType] = useState<'all' | 'classical' | 'quantum'>('all');
  const [zoomLevel, setZoomLevel] = useState(1);
  const chartRef = useRef<HTMLDivElement>(null);

  // Generate sample data for efficient frontier
  useEffect(() => {
    const generatePortfolioData = () => {
      const points: PortfolioPoint[] = [];
      
      // Generate classical portfolios
      for (let i = 0; i < 50; i++) {
        const risk = 5 + Math.random() * 25; // 5-30% risk
        const return_ = 2 + Math.random() * 15; // 2-17% return
        const sharpeRatio = return_ / risk;
        
        points.push({
          id: `classical-${i}`,
          risk,
          return: return_,
          sharpeRatio,
          allocation: `Classical ${i + 1}`,
          type: 'classical',
          quantumEnhancement: 0,
          esgScore: 60 + Math.random() * 30,
          volatility: risk * 0.8,
          maxDrawdown: risk * 1.2,
          color: '#6b7280',
          size: 6,
        });
      }

      // Generate quantum-enhanced portfolios (better risk-return profile)
      for (let i = 0; i < 30; i++) {
        const baseRisk = 5 + Math.random() * 20;
        const risk = baseRisk * (0.8 + Math.random() * 0.3); // 20% better on average
        const baseReturn = 3 + Math.random() * 12;
        const return_ = baseReturn * (1.1 + Math.random() * 0.4); // 10-50% better
        const sharpeRatio = return_ / risk;
        const quantumEnhancement = 10 + Math.random() * 40;
        
        points.push({
          id: `quantum-${i}`,
          risk,
          return: return_,
          sharpeRatio,
          allocation: `Quantum ${i + 1}`,
          type: 'quantum',
          quantumEnhancement,
          esgScore: 70 + Math.random() * 25,
          volatility: risk * 0.7,
          maxDrawdown: risk * 1.0,
          color: '#8b5cf6',
          size: 8,
        });
      }

      // Add current portfolio
      points.push({
        id: 'current',
        risk: 12.5,
        return: 8.2,
        sharpeRatio: 0.66,
        allocation: 'Current Portfolio',
        type: 'current',
        quantumEnhancement: 15.3,
        esgScore: 82,
        volatility: 10.0,
        maxDrawdown: 8.2,
        color: '#ef4444',
        size: 12,
      });

      // Add target portfolio
      points.push({
        id: 'target',
        risk: 10.8,
        return: 11.5,
        sharpeRatio: 1.06,
        allocation: 'Target Portfolio',
        type: 'target',
        quantumEnhancement: 28.7,
        esgScore: 88,
        volatility: 8.6,
        maxDrawdown: 6.5,
        color: '#10b981',
        size: 12,
      });

      setPortfolioPoints(points);
    };

    generatePortfolioData();
  }, []);

  // Calculate efficient frontier
  const calculateEfficientFrontier = () => {
    const sortedPoints = [...portfolioPoints]
      .filter(p => p.type !== 'current' && p.type !== 'target')
      .sort((a, b) => a.risk - b.risk);

    const frontier: PortfolioPoint[] = [];
    let maxReturn = 0;

    sortedPoints.forEach(point => {
      if (point.return > maxReturn) {
        maxReturn = point.return;
        frontier.push(point);
      }
    });

    return frontier;
  };

  const efficientFrontier = calculateEfficientFrontier();

  const filteredPoints = portfolioPoints.filter(point => {
    if (filterType === 'all') return true;
    return point.type === filterType;
  });

  const CustomTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      const point = payload[0].payload as PortfolioPoint;
      return (
        <div className="bg-gray-800 border border-gray-700 rounded-lg p-4 shadow-lg">
          <div className="text-white font-semibold mb-2">{point.allocation}</div>
          <div className="space-y-1 text-sm">
            <div className="text-gray-300">Risk: <span className="text-white">{point.risk.toFixed(2)}%</span></div>
            <div className="text-gray-300">Return: <span className="text-white">{point.return.toFixed(2)}%</span></div>
            <div className="text-gray-300">Sharpe Ratio: <span className="text-white">{point.sharpeRatio.toFixed(2)}</span></div>
            {point.type === 'quantum' && (
              <div className="text-gray-300">Quantum Enhancement: <span className="text-purple-400">{point.quantumEnhancement.toFixed(1)}%</span></div>
            )}
            <div className="text-gray-300">ESG Score: <span className="text-white">{point.esgScore.toFixed(0)}</span></div>
            <div className="text-gray-300">Max Drawdown: <span className="text-white">{point.maxDrawdown.toFixed(1)}%</span></div>
          </div>
        </div>
      );
    }
    return null;
  };

  const exportChart = () => {
    if (chartRef.current) {
      const canvas = document.createElement('canvas');
      const context = canvas.getContext('2d');
      if (context) {
        canvas.width = 800;
        canvas.height = 600;
        context.fillStyle = '#1f2937';
        context.fillRect(0, 0, 800, 600);
        
        // Draw title
        context.fillStyle = '#ffffff';
        context.font = '24px Arial';
        context.fillText('Risk-Return Scatter Plot', 50, 50);
        
        // Draw axes
        context.strokeStyle = '#6b7280';
        context.lineWidth = 2;
        context.beginPath();
        context.moveTo(100, 500);
        context.lineTo(700, 500);
        context.moveTo(100, 100);
        context.lineTo(100, 500);
        context.stroke();
        
        // Draw points
        filteredPoints.forEach(point => {
          const x = 100 + (point.risk / 30) * 600;
          const y = 500 - (point.return / 20) * 400;
          
          context.fillStyle = point.color;
          context.beginPath();
          context.arc(x, y, point.size, 0, 2 * Math.PI);
          context.fill();
        });
        
        // Download
        canvas.toBlob((blob) => {
          if (blob) {
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'risk-return-scatter.png';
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
      ['Allocation', 'Type', 'Risk (%)', 'Return (%)', 'Sharpe Ratio', 'Quantum Enhancement (%)', 'ESG Score', 'Max Drawdown (%)'],
      ...filteredPoints.map(point => [
        point.allocation,
        point.type,
        point.risk.toFixed(2),
        point.return.toFixed(2),
        point.sharpeRatio.toFixed(2),
        point.quantumEnhancement.toFixed(1),
        point.esgScore.toFixed(0),
        point.maxDrawdown.toFixed(1)
      ])
    ].map(row => row.join(',')).join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'risk-return-data.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const getCurrentPortfolio = () => portfolioPoints.find(p => p.type === 'current');
  const getTargetPortfolio = () => portfolioPoints.find(p => p.type === 'target');

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-purple-400 to-pink-500">
            <Target className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Risk-Return Efficient Frontier</h2>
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
            <Filter className="w-4 h-4" />
          </motion.button>
        </div>
      </div>

      {/* Controls */}
      <div className="flex items-center gap-4 mb-6">
        <div className="flex items-center gap-2">
          <label className="text-sm text-gray-400">Filter:</label>
          <select
            value={filterType}
            onChange={(e) => setFilterType(e.target.value as any)}
            className="px-3 py-1 bg-gray-800 border border-gray-600 rounded text-white text-sm"
          >
            <option value="all">All Portfolios</option>
            <option value="classical">Classical Only</option>
            <option value="quantum">Quantum Enhanced</option>
          </select>
        </div>

        <label className="flex items-center gap-2 text-sm text-gray-400">
          <input
            type="checkbox"
            checked={showEfficientFrontier}
            onChange={(e) => setShowEfficientFrontier(e.target.checked)}
            className="rounded"
          />
          Show Efficient Frontier
        </label>

        <label className="flex items-center gap-2 text-sm text-gray-400">
          <input
            type="checkbox"
            checked={showQuantumEnhancement}
            onChange={(e) => setShowQuantumEnhancement(e.target.checked)}
            className="rounded"
          />
          Highlight Quantum Enhancement
        </label>
      </div>

      {/* Chart */}
      <div ref={chartRef} className="relative">
        <ResponsiveContainer width="100%" height={500}>
          <ScatterChart
            margin={{ top: 20, right: 20, bottom: 20, left: 20 }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis 
              type="number" 
              dataKey="risk" 
              name="Risk" 
              unit="%" 
              stroke="#9ca3af"
              domain={[0, 30]}
            />
            <YAxis 
              type="number" 
              dataKey="return" 
              name="Return" 
              unit="%" 
              stroke="#9ca3af"
              domain={[0, 20]}
            />
            <Tooltip content={<CustomTooltip />} />
            <Legend />

            {/* Efficient Frontier Line */}
            {showEfficientFrontier && (
              <ReferenceLine
                stroke="#8b5cf6"
                strokeDasharray="5 5"
                strokeWidth={2}
                label="Efficient Frontier"
              />
            )}

            {/* Risk-Free Rate Line */}
            <ReferenceLine
              y={2}
              stroke="#6b7280"
              strokeDasharray="3 3"
              label="Risk-Free Rate (2%)"
            />

            {/* Scatter Points */}
            <Scatter
              data={filteredPoints.filter(p => p.type === 'classical')}
              fill="#6b7280"
              shape="circle"
            />
            
            <Scatter
              data={filteredPoints.filter(p => p.type === 'quantum')}
              fill="#8b5cf6"
              shape="circle"
            />
            
            <Scatter
              data={filteredPoints.filter(p => p.type === 'current')}
              fill="#ef4444"
              shape="diamond"
            />
            
            <Scatter
              data={filteredPoints.filter(p => p.type === 'target')}
              fill="#10b981"
              shape="diamond"
            />
          </ScatterChart>
        </ResponsiveContainer>
      </div>

      {/* Portfolio Comparison */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-6">
        {/* Current vs Target */}
        <div className="bg-gray-800/30 rounded-lg p-4">
          <h3 className="text-white font-medium mb-4">Portfolio Comparison</h3>
          <div className="space-y-4">
            {getCurrentPortfolio() && (
              <div className="flex items-center justify-between p-3 bg-red-500/10 border border-red-500/20 rounded-lg">
                <div>
                  <div className="text-white font-medium">Current Portfolio</div>
                  <div className="text-sm text-gray-400">
                    Risk: {getCurrentPortfolio()?.risk.toFixed(1)}% | Return: {getCurrentPortfolio()?.return.toFixed(1)}%
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-lg font-bold text-white">
                    {getCurrentPortfolio()?.sharpeRatio.toFixed(2)}
                  </div>
                  <div className="text-sm text-gray-400">Sharpe Ratio</div>
                </div>
              </div>
            )}
            
            {getTargetPortfolio() && (
              <div className="flex items-center justify-between p-3 bg-green-500/10 border border-green-500/20 rounded-lg">
                <div>
                  <div className="text-white font-medium">Target Portfolio</div>
                  <div className="text-sm text-gray-400">
                    Risk: {getTargetPortfolio()?.risk.toFixed(1)}% | Return: {getTargetPortfolio()?.return.toFixed(1)}%
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-lg font-bold text-white">
                    {getTargetPortfolio()?.sharpeRatio.toFixed(2)}
                  </div>
                  <div className="text-sm text-gray-400">Sharpe Ratio</div>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Quantum Enhancement Analysis */}
        <div className="bg-gray-800/30 rounded-lg p-4">
          <h3 className="text-white font-medium mb-4">Quantum Enhancement</h3>
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-gray-400">Average Classical Sharpe</span>
              <span className="text-white">
                {(portfolioPoints.filter(p => p.type === 'classical').reduce((sum, p) => sum + p.sharpeRatio, 0) / portfolioPoints.filter(p => p.type === 'classical').length).toFixed(2)}
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-gray-400">Average Quantum Sharpe</span>
              <span className="text-purple-400">
                {(portfolioPoints.filter(p => p.type === 'quantum').reduce((sum, p) => sum + p.sharpeRatio, 0) / portfolioPoints.filter(p => p.type === 'quantum').length).toFixed(2)}
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-gray-400">Improvement</span>
              <span className="text-green-400">
                {(() => {
                  const classicalAvg = portfolioPoints.filter(p => p.type === 'classical').reduce((sum, p) => sum + p.sharpeRatio, 0) / portfolioPoints.filter(p => p.type === 'classical').length;
                  const quantumAvg = portfolioPoints.filter(p => p.type === 'quantum').reduce((sum, p) => sum + p.sharpeRatio, 0) / portfolioPoints.filter(p => p.type === 'quantum').length;
                  return (((quantumAvg / classicalAvg) - 1) * 100).toFixed(1);
                })()}%
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Legend */}
      <div className="mt-6 p-4 bg-gray-800/30 rounded-lg">
        <h3 className="text-white font-medium mb-3">Legend</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-gray-500 rounded-full"></div>
            <span className="text-sm text-gray-400">Classical Portfolios</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-purple-500 rounded-full"></div>
            <span className="text-sm text-gray-400">Quantum Enhanced</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-red-500 transform rotate-45"></div>
            <span className="text-sm text-gray-400">Current Portfolio</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-green-500 transform rotate-45"></div>
            <span className="text-sm text-gray-400">Target Portfolio</span>
          </div>
        </div>
      </div>
    </div>
  );
} 

import React, { useState, useRef, useEffect } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { ScatterChart, Scatter, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend, ReferenceLine, ReferenceArea } from 'recharts';
import { TrendingUp, Zap, Target, Download, Filter, Maximize2 } from 'lucide-react';
import { motion } from 'framer-motion';
import * as d3 from 'd3';

interface PortfolioPoint {
  id: string;
  risk: number;
  return: number;
  sharpeRatio: number;
  allocation: string;
  type: 'classical' | 'quantum' | 'current' | 'target';
  quantumEnhancement: number;
  esgScore: number;
  volatility: number;
  maxDrawdown: number;
  color: string;
  size: number;
}

export default function RiskReturnScatterPlot() {
  const { appState } = useWebSocket();
  const [portfolioPoints, setPortfolioPoints] = useState<PortfolioPoint[]>([]);
  const [selectedPoint, setSelectedPoint] = useState<PortfolioPoint | null>(null);
  const [showEfficientFrontier, setShowEfficientFrontier] = useState(true);
  const [showQuantumEnhancement, setShowQuantumEnhancement] = useState(true);
  const [filterType, setFilterType] = useState<'all' | 'classical' | 'quantum'>('all');
  const [zoomLevel, setZoomLevel] = useState(1);
  const chartRef = useRef<HTMLDivElement>(null);

  // Generate sample data for efficient frontier
  useEffect(() => {
    const generatePortfolioData = () => {
      const points: PortfolioPoint[] = [];
      
      // Generate classical portfolios
      for (let i = 0; i < 50; i++) {
        const risk = 5 + Math.random() * 25; // 5-30% risk
        const return_ = 2 + Math.random() * 15; // 2-17% return
        const sharpeRatio = return_ / risk;
        
        points.push({
          id: `classical-${i}`,
          risk,
          return: return_,
          sharpeRatio,
          allocation: `Classical ${i + 1}`,
          type: 'classical',
          quantumEnhancement: 0,
          esgScore: 60 + Math.random() * 30,
          volatility: risk * 0.8,
          maxDrawdown: risk * 1.2,
          color: '#6b7280',
          size: 6,
        });
      }

      // Generate quantum-enhanced portfolios (better risk-return profile)
      for (let i = 0; i < 30; i++) {
        const baseRisk = 5 + Math.random() * 20;
        const risk = baseRisk * (0.8 + Math.random() * 0.3); // 20% better on average
        const baseReturn = 3 + Math.random() * 12;
        const return_ = baseReturn * (1.1 + Math.random() * 0.4); // 10-50% better
        const sharpeRatio = return_ / risk;
        const quantumEnhancement = 10 + Math.random() * 40;
        
        points.push({
          id: `quantum-${i}`,
          risk,
          return: return_,
          sharpeRatio,
          allocation: `Quantum ${i + 1}`,
          type: 'quantum',
          quantumEnhancement,
          esgScore: 70 + Math.random() * 25,
          volatility: risk * 0.7,
          maxDrawdown: risk * 1.0,
          color: '#8b5cf6',
          size: 8,
        });
      }

      // Add current portfolio
      points.push({
        id: 'current',
        risk: 12.5,
        return: 8.2,
        sharpeRatio: 0.66,
        allocation: 'Current Portfolio',
        type: 'current',
        quantumEnhancement: 15.3,
        esgScore: 82,
        volatility: 10.0,
        maxDrawdown: 8.2,
        color: '#ef4444',
        size: 12,
      });

      // Add target portfolio
      points.push({
        id: 'target',
        risk: 10.8,
        return: 11.5,
        sharpeRatio: 1.06,
        allocation: 'Target Portfolio',
        type: 'target',
        quantumEnhancement: 28.7,
        esgScore: 88,
        volatility: 8.6,
        maxDrawdown: 6.5,
        color: '#10b981',
        size: 12,
      });

      setPortfolioPoints(points);
    };

    generatePortfolioData();
  }, []);

  // Calculate efficient frontier
  const calculateEfficientFrontier = () => {
    const sortedPoints = [...portfolioPoints]
      .filter(p => p.type !== 'current' && p.type !== 'target')
      .sort((a, b) => a.risk - b.risk);

    const frontier: PortfolioPoint[] = [];
    let maxReturn = 0;

    sortedPoints.forEach(point => {
      if (point.return > maxReturn) {
        maxReturn = point.return;
        frontier.push(point);
      }
    });

    return frontier;
  };

  const efficientFrontier = calculateEfficientFrontier();

  const filteredPoints = portfolioPoints.filter(point => {
    if (filterType === 'all') return true;
    return point.type === filterType;
  });

  const CustomTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      const point = payload[0].payload as PortfolioPoint;
      return (
        <div className="bg-gray-800 border border-gray-700 rounded-lg p-4 shadow-lg">
          <div className="text-white font-semibold mb-2">{point.allocation}</div>
          <div className="space-y-1 text-sm">
            <div className="text-gray-300">Risk: <span className="text-white">{point.risk.toFixed(2)}%</span></div>
            <div className="text-gray-300">Return: <span className="text-white">{point.return.toFixed(2)}%</span></div>
            <div className="text-gray-300">Sharpe Ratio: <span className="text-white">{point.sharpeRatio.toFixed(2)}</span></div>
            {point.type === 'quantum' && (
              <div className="text-gray-300">Quantum Enhancement: <span className="text-purple-400">{point.quantumEnhancement.toFixed(1)}%</span></div>
            )}
            <div className="text-gray-300">ESG Score: <span className="text-white">{point.esgScore.toFixed(0)}</span></div>
            <div className="text-gray-300">Max Drawdown: <span className="text-white">{point.maxDrawdown.toFixed(1)}%</span></div>
          </div>
        </div>
      );
    }
    return null;
  };

  const exportChart = () => {
    if (chartRef.current) {
      const canvas = document.createElement('canvas');
      const context = canvas.getContext('2d');
      if (context) {
        canvas.width = 800;
        canvas.height = 600;
        context.fillStyle = '#1f2937';
        context.fillRect(0, 0, 800, 600);
        
        // Draw title
        context.fillStyle = '#ffffff';
        context.font = '24px Arial';
        context.fillText('Risk-Return Scatter Plot', 50, 50);
        
        // Draw axes
        context.strokeStyle = '#6b7280';
        context.lineWidth = 2;
        context.beginPath();
        context.moveTo(100, 500);
        context.lineTo(700, 500);
        context.moveTo(100, 100);
        context.lineTo(100, 500);
        context.stroke();
        
        // Draw points
        filteredPoints.forEach(point => {
          const x = 100 + (point.risk / 30) * 600;
          const y = 500 - (point.return / 20) * 400;
          
          context.fillStyle = point.color;
          context.beginPath();
          context.arc(x, y, point.size, 0, 2 * Math.PI);
          context.fill();
        });
        
        // Download
        canvas.toBlob((blob) => {
          if (blob) {
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'risk-return-scatter.png';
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
      ['Allocation', 'Type', 'Risk (%)', 'Return (%)', 'Sharpe Ratio', 'Quantum Enhancement (%)', 'ESG Score', 'Max Drawdown (%)'],
      ...filteredPoints.map(point => [
        point.allocation,
        point.type,
        point.risk.toFixed(2),
        point.return.toFixed(2),
        point.sharpeRatio.toFixed(2),
        point.quantumEnhancement.toFixed(1),
        point.esgScore.toFixed(0),
        point.maxDrawdown.toFixed(1)
      ])
    ].map(row => row.join(',')).join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'risk-return-data.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const getCurrentPortfolio = () => portfolioPoints.find(p => p.type === 'current');
  const getTargetPortfolio = () => portfolioPoints.find(p => p.type === 'target');

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-purple-400 to-pink-500">
            <Target className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Risk-Return Efficient Frontier</h2>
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
            <Filter className="w-4 h-4" />
          </motion.button>
        </div>
      </div>

      {/* Controls */}
      <div className="flex items-center gap-4 mb-6">
        <div className="flex items-center gap-2">
          <label className="text-sm text-gray-400">Filter:</label>
          <select
            value={filterType}
            onChange={(e) => setFilterType(e.target.value as any)}
            className="px-3 py-1 bg-gray-800 border border-gray-600 rounded text-white text-sm"
          >
            <option value="all">All Portfolios</option>
            <option value="classical">Classical Only</option>
            <option value="quantum">Quantum Enhanced</option>
          </select>
        </div>

        <label className="flex items-center gap-2 text-sm text-gray-400">
          <input
            type="checkbox"
            checked={showEfficientFrontier}
            onChange={(e) => setShowEfficientFrontier(e.target.checked)}
            className="rounded"
          />
          Show Efficient Frontier
        </label>

        <label className="flex items-center gap-2 text-sm text-gray-400">
          <input
            type="checkbox"
            checked={showQuantumEnhancement}
            onChange={(e) => setShowQuantumEnhancement(e.target.checked)}
            className="rounded"
          />
          Highlight Quantum Enhancement
        </label>
      </div>

      {/* Chart */}
      <div ref={chartRef} className="relative">
        <ResponsiveContainer width="100%" height={500}>
          <ScatterChart
            margin={{ top: 20, right: 20, bottom: 20, left: 20 }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
            <XAxis 
              type="number" 
              dataKey="risk" 
              name="Risk" 
              unit="%" 
              stroke="#9ca3af"
              domain={[0, 30]}
            />
            <YAxis 
              type="number" 
              dataKey="return" 
              name="Return" 
              unit="%" 
              stroke="#9ca3af"
              domain={[0, 20]}
            />
            <Tooltip content={<CustomTooltip />} />
            <Legend />

            {/* Efficient Frontier Line */}
            {showEfficientFrontier && (
              <ReferenceLine
                stroke="#8b5cf6"
                strokeDasharray="5 5"
                strokeWidth={2}
                label="Efficient Frontier"
              />
            )}

            {/* Risk-Free Rate Line */}
            <ReferenceLine
              y={2}
              stroke="#6b7280"
              strokeDasharray="3 3"
              label="Risk-Free Rate (2%)"
            />

            {/* Scatter Points */}
            <Scatter
              data={filteredPoints.filter(p => p.type === 'classical')}
              fill="#6b7280"
              shape="circle"
            />
            
            <Scatter
              data={filteredPoints.filter(p => p.type === 'quantum')}
              fill="#8b5cf6"
              shape="circle"
            />
            
            <Scatter
              data={filteredPoints.filter(p => p.type === 'current')}
              fill="#ef4444"
              shape="diamond"
            />
            
            <Scatter
              data={filteredPoints.filter(p => p.type === 'target')}
              fill="#10b981"
              shape="diamond"
            />
          </ScatterChart>
        </ResponsiveContainer>
      </div>

      {/* Portfolio Comparison */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mt-6">
        {/* Current vs Target */}
        <div className="bg-gray-800/30 rounded-lg p-4">
          <h3 className="text-white font-medium mb-4">Portfolio Comparison</h3>
          <div className="space-y-4">
            {getCurrentPortfolio() && (
              <div className="flex items-center justify-between p-3 bg-red-500/10 border border-red-500/20 rounded-lg">
                <div>
                  <div className="text-white font-medium">Current Portfolio</div>
                  <div className="text-sm text-gray-400">
                    Risk: {getCurrentPortfolio()?.risk.toFixed(1)}% | Return: {getCurrentPortfolio()?.return.toFixed(1)}%
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-lg font-bold text-white">
                    {getCurrentPortfolio()?.sharpeRatio.toFixed(2)}
                  </div>
                  <div className="text-sm text-gray-400">Sharpe Ratio</div>
                </div>
              </div>
            )}
            
            {getTargetPortfolio() && (
              <div className="flex items-center justify-between p-3 bg-green-500/10 border border-green-500/20 rounded-lg">
                <div>
                  <div className="text-white font-medium">Target Portfolio</div>
                  <div className="text-sm text-gray-400">
                    Risk: {getTargetPortfolio()?.risk.toFixed(1)}% | Return: {getTargetPortfolio()?.return.toFixed(1)}%
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-lg font-bold text-white">
                    {getTargetPortfolio()?.sharpeRatio.toFixed(2)}
                  </div>
                  <div className="text-sm text-gray-400">Sharpe Ratio</div>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Quantum Enhancement Analysis */}
        <div className="bg-gray-800/30 rounded-lg p-4">
          <h3 className="text-white font-medium mb-4">Quantum Enhancement</h3>
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-gray-400">Average Classical Sharpe</span>
              <span className="text-white">
                {(portfolioPoints.filter(p => p.type === 'classical').reduce((sum, p) => sum + p.sharpeRatio, 0) / portfolioPoints.filter(p => p.type === 'classical').length).toFixed(2)}
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-gray-400">Average Quantum Sharpe</span>
              <span className="text-purple-400">
                {(portfolioPoints.filter(p => p.type === 'quantum').reduce((sum, p) => sum + p.sharpeRatio, 0) / portfolioPoints.filter(p => p.type === 'quantum').length).toFixed(2)}
              </span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-gray-400">Improvement</span>
              <span className="text-green-400">
                {(() => {
                  const classicalAvg = portfolioPoints.filter(p => p.type === 'classical').reduce((sum, p) => sum + p.sharpeRatio, 0) / portfolioPoints.filter(p => p.type === 'classical').length;
                  const quantumAvg = portfolioPoints.filter(p => p.type === 'quantum').reduce((sum, p) => sum + p.sharpeRatio, 0) / portfolioPoints.filter(p => p.type === 'quantum').length;
                  return (((quantumAvg / classicalAvg) - 1) * 100).toFixed(1);
                })()}%
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Legend */}
      <div className="mt-6 p-4 bg-gray-800/30 rounded-lg">
        <h3 className="text-white font-medium mb-3">Legend</h3>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-gray-500 rounded-full"></div>
            <span className="text-sm text-gray-400">Classical Portfolios</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-purple-500 rounded-full"></div>
            <span className="text-sm text-gray-400">Quantum Enhanced</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-red-500 transform rotate-45"></div>
            <span className="text-sm text-gray-400">Current Portfolio</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-green-500 transform rotate-45"></div>
            <span className="text-sm text-gray-400">Target Portfolio</span>
          </div>
        </div>
      </div>
    </div>
  );
} 