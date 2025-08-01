'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { Download, Filter, Maximize2, TrendingUp, TrendingDown } from 'lucide-react';
import { motion } from 'framer-motion';
import * as d3 from 'd3';

interface CorrelationData {
  asset1: string;
  asset2: string;
  correlation: number;
  quantumCorrelation: number;
  volatility: number;
  beta: number;
}

export default function CorrelationHeatmap() {
  const { appState } = useWebSocket();
  const svgRef = useRef<SVGSVGElement>(null);
  const [correlationData, setCorrelationData] = useState<CorrelationData[]>([]);
  const [assets, setAssets] = useState<string[]>([]);
  const [selectedAsset, setSelectedAsset] = useState<string | null>(null);
  const [showQuantumCorrelation, setShowQuantumCorrelation] = useState(true);
  const [correlationThreshold, setCorrelationThreshold] = useState(0.3);
  const [colorScheme, setColorScheme] = useState<'diverging' | 'sequential'>('diverging');

  // Generate correlation data
  useEffect(() => {
    const assetList = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'NVDA', 'AMZN', 'META', 'NFLX'];
    setAssets(assetList);

    const generateCorrelationData = () => {
      const data: CorrelationData[] = [];
      
      for (let i = 0; i < assetList.length; i++) {
        for (let j = 0; j < assetList.length; j++) {
          const asset1 = assetList[i];
          const asset2 = assetList[j];
          
          if (i === j) {
            // Perfect correlation for same asset
            data.push({
              asset1,
              asset2,
              correlation: 1.0,
              quantumCorrelation: 1.0,
              volatility: 0.15 + Math.random() * 0.2,
              beta: 0.8 + Math.random() * 0.4,
            });
          } else {
            // Generate realistic correlations
            const baseCorrelation = 0.1 + Math.random() * 0.6;
            const correlation = Math.max(-0.8, Math.min(0.8, baseCorrelation));
            const quantumCorrelation = correlation + (Math.random() - 0.5) * 0.2; // Quantum enhancement
            
            data.push({
              asset1,
              asset2,
              correlation,
              quantumCorrelation,
              volatility: 0.15 + Math.random() * 0.2,
              beta: 0.8 + Math.random() * 0.4,
            });
          }
        }
      }
      
      setCorrelationData(data);
    };

    generateCorrelationData();
  }, []);

  // Create correlation matrix
  const createCorrelationMatrix = () => {
    if (!svgRef.current || assets.length === 0) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();

    const margin = { top: 60, right: 60, bottom: 60, left: 60 };
    const width = 600 - margin.left - margin.right;
    const height = 600 - margin.top - margin.bottom;

    const cellSize = Math.min(width, height) / assets.length;

    // Color scale
    const colorScale = colorScheme === 'diverging' 
      ? d3.scaleLinear<string>()
          .domain([-1, 0, 1])
          .range(['#ef4444', '#6b7280', '#10b981'])
      : d3.scaleSequential<string>()
          .domain([0, 1])
          .interpolator(d3.interpolateBlues);

    // Create correlation matrix
    const matrix = assets.map((asset1, i) =>
      assets.map((asset2, j) => {
        const data = correlationData.find(d => d.asset1 === asset1 && d.asset2 === asset2);
        return {
          x: i,
          y: j,
          asset1,
          asset2,
          correlation: data?.correlation || 0,
          quantumCorrelation: data?.quantumCorrelation || 0,
        };
      })
    ).flat();

    // Create cells
    svg.selectAll('.cell')
      .data(matrix)
      .enter()
      .append('rect')
      .attr('class', 'cell')
      .attr('x', d => margin.left + d.x * cellSize)
      .attr('y', d => margin.top + d.y * cellSize)
      .attr('width', cellSize - 1)
      .attr('height', cellSize - 1)
      .attr('fill', d => {
        const correlation = showQuantumCorrelation ? d.quantumCorrelation : d.correlation;
        return Math.abs(correlation) >= correlationThreshold ? colorScale(correlation) : '#374151';
      })
      .attr('stroke', '#1f2937')
      .attr('stroke-width', 0.5)
      .style('cursor', 'pointer')
      .on('mouseover', function(event, d) {
        d3.select(this).attr('stroke-width', 2).attr('stroke', '#ffffff');
        
        // Show tooltip
        const tooltip = d3.select('body').append('div')
          .attr('class', 'tooltip')
          .style('position', 'absolute')
          .style('background', '#1f2937')
          .style('border', '1px solid #374151')
          .style('border-radius', '8px')
          .style('padding', '12px')
          .style('color', 'white')
          .style('font-size', '12px')
          .style('pointer-events', 'none')
          .style('z-index', '1000');

        tooltip.html(`
          <div><strong>${d.asset1} vs ${d.asset2}</strong></div>
          <div>Classical Correlation: ${(d.correlation * 100).toFixed(1)}%</div>
          <div>Quantum Correlation: ${(d.quantumCorrelation * 100).toFixed(1)}%</div>
          <div>Enhancement: ${((d.quantumCorrelation - d.correlation) * 100).toFixed(1)}%</div>
        `);

        tooltip.style('left', (event.pageX + 10) + 'px')
               .style('top', (event.pageY - 10) + 'px');
      })
      .on('mouseout', function() {
        d3.select(this).attr('stroke-width', 0.5).attr('stroke', '#1f2937');
        d3.selectAll('.tooltip').remove();
      })
      .on('click', (event, d) => {
        setSelectedAsset(selectedAsset === d.asset1 ? null : d.asset1);
      });

    // Add asset labels
    svg.selectAll('.asset-label-x')
      .data(assets)
      .enter()
      .append('text')
      .attr('class', 'asset-label-x')
      .attr('x', (d, i) => margin.left + i * cellSize + cellSize / 2)
      .attr('y', margin.top - 10)
      .attr('text-anchor', 'middle')
      .attr('fill', '#9ca3af')
      .attr('font-size', '12px')
      .text(d => d);

    svg.selectAll('.asset-label-y')
      .data(assets)
      .enter()
      .append('text')
      .attr('class', 'asset-label-y')
      .attr('x', margin.left - 10)
      .attr('y', (d, i) => margin.top + i * cellSize + cellSize / 2)
      .attr('text-anchor', 'end')
      .attr('dominant-baseline', 'middle')
      .attr('fill', '#9ca3af')
      .attr('font-size', '12px')
      .text(d => d);

    // Add correlation values
    svg.selectAll('.correlation-value')
      .data(matrix)
      .enter()
      .append('text')
      .attr('class', 'correlation-value')
      .attr('x', d => margin.left + d.x * cellSize + cellSize / 2)
      .attr('y', d => margin.top + d.y * cellSize + cellSize / 2)
      .attr('text-anchor', 'middle')
      .attr('dominant-baseline', 'middle')
      .attr('fill', d => {
        const correlation = showQuantumCorrelation ? d.quantumCorrelation : d.correlation;
        return Math.abs(correlation) >= correlationThreshold ? '#ffffff' : '#6b7280';
      })
      .attr('font-size', '10px')
      .text(d => {
        const correlation = showQuantumCorrelation ? d.quantumCorrelation : d.correlation;
        return Math.abs(correlation) >= correlationThreshold ? (correlation * 100).toFixed(0) : '';
      });
  };

  useEffect(() => {
    createCorrelationMatrix();
  }, [correlationData, showQuantumCorrelation, correlationThreshold, colorScheme, selectedAsset]);

  const exportHeatmap = () => {
    if (svgRef.current) {
      const svgData = new XMLSerializer().serializeToString(svgRef.current);
      const svgBlob = new Blob([svgData], { type: 'image/svg+xml;charset=utf-8' });
      const svgUrl = URL.createObjectURL(svgBlob);
      const downloadLink = document.createElement('a');
      downloadLink.href = svgUrl;
      downloadLink.download = 'correlation-heatmap.svg';
      document.body.appendChild(downloadLink);
      downloadLink.click();
      document.body.removeChild(downloadLink);
    }
  };

  const exportData = () => {
    const csvContent = [
      ['Asset 1', 'Asset 2', 'Classical Correlation', 'Quantum Correlation', 'Enhancement'],
      ...correlationData.map(d => [
        d.asset1,
        d.asset2,
        (d.correlation * 100).toFixed(2),
        (d.quantumCorrelation * 100).toFixed(2),
        ((d.quantumCorrelation - d.correlation) * 100).toFixed(2)
      ])
    ].map(row => row.join(',')).join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'correlation-data.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const getAverageCorrelation = () => {
    const nonDiagonal = correlationData.filter(d => d.asset1 !== d.asset2);
    const classicalAvg = nonDiagonal.reduce((sum, d) => sum + d.correlation, 0) / nonDiagonal.length;
    const quantumAvg = nonDiagonal.reduce((sum, d) => sum + d.quantumCorrelation, 0) / nonDiagonal.length;
    return { classical: classicalAvg, quantum: quantumAvg };
  };

  const { classical: avgClassical, quantum: avgQuantum } = getAverageCorrelation();

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-blue-400 to-cyan-500">
            <TrendingUp className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Asset Correlation Heatmap</h2>
        </div>
        <div className="flex items-center gap-2">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={exportHeatmap}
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
          <label className="text-sm text-gray-400">Correlation Type:</label>
          <select
            value={showQuantumCorrelation ? 'quantum' : 'classical'}
            onChange={(e) => setShowQuantumCorrelation(e.target.value === 'quantum')}
            className="px-3 py-1 bg-gray-800 border border-gray-600 rounded text-white text-sm"
          >
            <option value="classical">Classical</option>
            <option value="quantum">Quantum Enhanced</option>
          </select>
        </div>

        <div className="flex items-center gap-2">
          <label className="text-sm text-gray-400">Threshold:</label>
          <input
            type="range"
            min="0"
            max="0.8"
            step="0.1"
            value={correlationThreshold}
            onChange={(e) => setCorrelationThreshold(parseFloat(e.target.value))}
            className="w-24"
          />
          <span className="text-sm text-gray-400">{correlationThreshold.toFixed(1)}</span>
        </div>

        <div className="flex items-center gap-2">
          <label className="text-sm text-gray-400">Color Scheme:</label>
          <select
            value={colorScheme}
            onChange={(e) => setColorScheme(e.target.value as any)}
            className="px-3 py-1 bg-gray-800 border border-gray-600 rounded text-white text-sm"
          >
            <option value="diverging">Diverging</option>
            <option value="sequential">Sequential</option>
          </select>
        </div>
      </div>

      {/* Heatmap */}
      <div className="flex justify-center mb-6">
        <svg
          ref={svgRef}
          width="600"
          height="600"
          className="border border-gray-700 rounded-lg"
        />
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-gray-800/30 rounded-lg p-4">
          <h3 className="text-white font-medium mb-3">Average Correlations</h3>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-gray-400">Classical:</span>
              <span className="text-white">{(avgClassical * 100).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Quantum:</span>
              <span className="text-purple-400">{(avgQuantum * 100).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Improvement:</span>
              <span className="text-green-400">{((avgQuantum - avgClassical) * 100).toFixed(1)}%</span>
            </div>
          </div>
        </div>

        <div className="bg-gray-800/30 rounded-lg p-4">
          <h3 className="text-white font-medium mb-3">Correlation Distribution</h3>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-gray-400">High (&gt;0.5):</span>
              <span className="text-red-400">
                {correlationData.filter(d => Math.abs(d.correlation) > 0.5).length}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Medium (0.2-0.5):</span>
              <span className="text-yellow-400">
                {correlationData.filter(d => Math.abs(d.correlation) > 0.2 && Math.abs(d.correlation) <= 0.5).length}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Low (&lt;0.2):</span>
              <span className="text-green-400">
                {correlationData.filter(d => Math.abs(d.correlation) <= 0.2).length}
              </span>
            </div>
          </div>
        </div>

        <div className="bg-gray-800/30 rounded-lg p-4">
          <h3 className="text-white font-medium mb-3">Quantum Enhancement</h3>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-gray-400">Positive:</span>
              <span className="text-green-400">
                {correlationData.filter(d => d.quantumCorrelation > d.correlation).length}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Neutral:</span>
              <span className="text-gray-400">
                {correlationData.filter(d => Math.abs(d.quantumCorrelation - d.correlation) < 0.01).length}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Negative:</span>
              <span className="text-red-400">
                {correlationData.filter(d => d.quantumCorrelation < d.correlation).length}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Legend */}
      <div className="mt-6 p-4 bg-gray-800/30 rounded-lg">
        <h3 className="text-white font-medium mb-3">Color Legend</h3>
        <div className="flex items-center gap-6">
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-red-500 rounded"></div>
            <span className="text-sm text-gray-400">Negative Correlation</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-gray-500 rounded"></div>
            <span className="text-sm text-gray-400">No Correlation</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-green-500 rounded"></div>
            <span className="text-sm text-gray-400">Positive Correlation</span>
          </div>
        </div>
      </div>
    </div>
  );
} 

import React, { useState, useRef, useEffect } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { Download, Filter, Maximize2, TrendingUp, TrendingDown } from 'lucide-react';
import { motion } from 'framer-motion';
import * as d3 from 'd3';

interface CorrelationData {
  asset1: string;
  asset2: string;
  correlation: number;
  quantumCorrelation: number;
  volatility: number;
  beta: number;
}

export default function CorrelationHeatmap() {
  const { appState } = useWebSocket();
  const svgRef = useRef<SVGSVGElement>(null);
  const [correlationData, setCorrelationData] = useState<CorrelationData[]>([]);
  const [assets, setAssets] = useState<string[]>([]);
  const [selectedAsset, setSelectedAsset] = useState<string | null>(null);
  const [showQuantumCorrelation, setShowQuantumCorrelation] = useState(true);
  const [correlationThreshold, setCorrelationThreshold] = useState(0.3);
  const [colorScheme, setColorScheme] = useState<'diverging' | 'sequential'>('diverging');

  // Generate correlation data
  useEffect(() => {
    const assetList = ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'NVDA', 'AMZN', 'META', 'NFLX'];
    setAssets(assetList);

    const generateCorrelationData = () => {
      const data: CorrelationData[] = [];
      
      for (let i = 0; i < assetList.length; i++) {
        for (let j = 0; j < assetList.length; j++) {
          const asset1 = assetList[i];
          const asset2 = assetList[j];
          
          if (i === j) {
            // Perfect correlation for same asset
            data.push({
              asset1,
              asset2,
              correlation: 1.0,
              quantumCorrelation: 1.0,
              volatility: 0.15 + Math.random() * 0.2,
              beta: 0.8 + Math.random() * 0.4,
            });
          } else {
            // Generate realistic correlations
            const baseCorrelation = 0.1 + Math.random() * 0.6;
            const correlation = Math.max(-0.8, Math.min(0.8, baseCorrelation));
            const quantumCorrelation = correlation + (Math.random() - 0.5) * 0.2; // Quantum enhancement
            
            data.push({
              asset1,
              asset2,
              correlation,
              quantumCorrelation,
              volatility: 0.15 + Math.random() * 0.2,
              beta: 0.8 + Math.random() * 0.4,
            });
          }
        }
      }
      
      setCorrelationData(data);
    };

    generateCorrelationData();
  }, []);

  // Create correlation matrix
  const createCorrelationMatrix = () => {
    if (!svgRef.current || assets.length === 0) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();

    const margin = { top: 60, right: 60, bottom: 60, left: 60 };
    const width = 600 - margin.left - margin.right;
    const height = 600 - margin.top - margin.bottom;

    const cellSize = Math.min(width, height) / assets.length;

    // Color scale
    const colorScale = colorScheme === 'diverging' 
      ? d3.scaleLinear<string>()
          .domain([-1, 0, 1])
          .range(['#ef4444', '#6b7280', '#10b981'])
      : d3.scaleSequential<string>()
          .domain([0, 1])
          .interpolator(d3.interpolateBlues);

    // Create correlation matrix
    const matrix = assets.map((asset1, i) =>
      assets.map((asset2, j) => {
        const data = correlationData.find(d => d.asset1 === asset1 && d.asset2 === asset2);
        return {
          x: i,
          y: j,
          asset1,
          asset2,
          correlation: data?.correlation || 0,
          quantumCorrelation: data?.quantumCorrelation || 0,
        };
      })
    ).flat();

    // Create cells
    svg.selectAll('.cell')
      .data(matrix)
      .enter()
      .append('rect')
      .attr('class', 'cell')
      .attr('x', d => margin.left + d.x * cellSize)
      .attr('y', d => margin.top + d.y * cellSize)
      .attr('width', cellSize - 1)
      .attr('height', cellSize - 1)
      .attr('fill', d => {
        const correlation = showQuantumCorrelation ? d.quantumCorrelation : d.correlation;
        return Math.abs(correlation) >= correlationThreshold ? colorScale(correlation) : '#374151';
      })
      .attr('stroke', '#1f2937')
      .attr('stroke-width', 0.5)
      .style('cursor', 'pointer')
      .on('mouseover', function(event, d) {
        d3.select(this).attr('stroke-width', 2).attr('stroke', '#ffffff');
        
        // Show tooltip
        const tooltip = d3.select('body').append('div')
          .attr('class', 'tooltip')
          .style('position', 'absolute')
          .style('background', '#1f2937')
          .style('border', '1px solid #374151')
          .style('border-radius', '8px')
          .style('padding', '12px')
          .style('color', 'white')
          .style('font-size', '12px')
          .style('pointer-events', 'none')
          .style('z-index', '1000');

        tooltip.html(`
          <div><strong>${d.asset1} vs ${d.asset2}</strong></div>
          <div>Classical Correlation: ${(d.correlation * 100).toFixed(1)}%</div>
          <div>Quantum Correlation: ${(d.quantumCorrelation * 100).toFixed(1)}%</div>
          <div>Enhancement: ${((d.quantumCorrelation - d.correlation) * 100).toFixed(1)}%</div>
        `);

        tooltip.style('left', (event.pageX + 10) + 'px')
               .style('top', (event.pageY - 10) + 'px');
      })
      .on('mouseout', function() {
        d3.select(this).attr('stroke-width', 0.5).attr('stroke', '#1f2937');
        d3.selectAll('.tooltip').remove();
      })
      .on('click', (event, d) => {
        setSelectedAsset(selectedAsset === d.asset1 ? null : d.asset1);
      });

    // Add asset labels
    svg.selectAll('.asset-label-x')
      .data(assets)
      .enter()
      .append('text')
      .attr('class', 'asset-label-x')
      .attr('x', (d, i) => margin.left + i * cellSize + cellSize / 2)
      .attr('y', margin.top - 10)
      .attr('text-anchor', 'middle')
      .attr('fill', '#9ca3af')
      .attr('font-size', '12px')
      .text(d => d);

    svg.selectAll('.asset-label-y')
      .data(assets)
      .enter()
      .append('text')
      .attr('class', 'asset-label-y')
      .attr('x', margin.left - 10)
      .attr('y', (d, i) => margin.top + i * cellSize + cellSize / 2)
      .attr('text-anchor', 'end')
      .attr('dominant-baseline', 'middle')
      .attr('fill', '#9ca3af')
      .attr('font-size', '12px')
      .text(d => d);

    // Add correlation values
    svg.selectAll('.correlation-value')
      .data(matrix)
      .enter()
      .append('text')
      .attr('class', 'correlation-value')
      .attr('x', d => margin.left + d.x * cellSize + cellSize / 2)
      .attr('y', d => margin.top + d.y * cellSize + cellSize / 2)
      .attr('text-anchor', 'middle')
      .attr('dominant-baseline', 'middle')
      .attr('fill', d => {
        const correlation = showQuantumCorrelation ? d.quantumCorrelation : d.correlation;
        return Math.abs(correlation) >= correlationThreshold ? '#ffffff' : '#6b7280';
      })
      .attr('font-size', '10px')
      .text(d => {
        const correlation = showQuantumCorrelation ? d.quantumCorrelation : d.correlation;
        return Math.abs(correlation) >= correlationThreshold ? (correlation * 100).toFixed(0) : '';
      });
  };

  useEffect(() => {
    createCorrelationMatrix();
  }, [correlationData, showQuantumCorrelation, correlationThreshold, colorScheme, selectedAsset]);

  const exportHeatmap = () => {
    if (svgRef.current) {
      const svgData = new XMLSerializer().serializeToString(svgRef.current);
      const svgBlob = new Blob([svgData], { type: 'image/svg+xml;charset=utf-8' });
      const svgUrl = URL.createObjectURL(svgBlob);
      const downloadLink = document.createElement('a');
      downloadLink.href = svgUrl;
      downloadLink.download = 'correlation-heatmap.svg';
      document.body.appendChild(downloadLink);
      downloadLink.click();
      document.body.removeChild(downloadLink);
    }
  };

  const exportData = () => {
    const csvContent = [
      ['Asset 1', 'Asset 2', 'Classical Correlation', 'Quantum Correlation', 'Enhancement'],
      ...correlationData.map(d => [
        d.asset1,
        d.asset2,
        (d.correlation * 100).toFixed(2),
        (d.quantumCorrelation * 100).toFixed(2),
        ((d.quantumCorrelation - d.correlation) * 100).toFixed(2)
      ])
    ].map(row => row.join(',')).join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'correlation-data.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const getAverageCorrelation = () => {
    const nonDiagonal = correlationData.filter(d => d.asset1 !== d.asset2);
    const classicalAvg = nonDiagonal.reduce((sum, d) => sum + d.correlation, 0) / nonDiagonal.length;
    const quantumAvg = nonDiagonal.reduce((sum, d) => sum + d.quantumCorrelation, 0) / nonDiagonal.length;
    return { classical: classicalAvg, quantum: quantumAvg };
  };

  const { classical: avgClassical, quantum: avgQuantum } = getAverageCorrelation();

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-blue-400 to-cyan-500">
            <TrendingUp className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Asset Correlation Heatmap</h2>
        </div>
        <div className="flex items-center gap-2">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={exportHeatmap}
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
          <label className="text-sm text-gray-400">Correlation Type:</label>
          <select
            value={showQuantumCorrelation ? 'quantum' : 'classical'}
            onChange={(e) => setShowQuantumCorrelation(e.target.value === 'quantum')}
            className="px-3 py-1 bg-gray-800 border border-gray-600 rounded text-white text-sm"
          >
            <option value="classical">Classical</option>
            <option value="quantum">Quantum Enhanced</option>
          </select>
        </div>

        <div className="flex items-center gap-2">
          <label className="text-sm text-gray-400">Threshold:</label>
          <input
            type="range"
            min="0"
            max="0.8"
            step="0.1"
            value={correlationThreshold}
            onChange={(e) => setCorrelationThreshold(parseFloat(e.target.value))}
            className="w-24"
          />
          <span className="text-sm text-gray-400">{correlationThreshold.toFixed(1)}</span>
        </div>

        <div className="flex items-center gap-2">
          <label className="text-sm text-gray-400">Color Scheme:</label>
          <select
            value={colorScheme}
            onChange={(e) => setColorScheme(e.target.value as any)}
            className="px-3 py-1 bg-gray-800 border border-gray-600 rounded text-white text-sm"
          >
            <option value="diverging">Diverging</option>
            <option value="sequential">Sequential</option>
          </select>
        </div>
      </div>

      {/* Heatmap */}
      <div className="flex justify-center mb-6">
        <svg
          ref={svgRef}
          width="600"
          height="600"
          className="border border-gray-700 rounded-lg"
        />
      </div>

      {/* Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-gray-800/30 rounded-lg p-4">
          <h3 className="text-white font-medium mb-3">Average Correlations</h3>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-gray-400">Classical:</span>
              <span className="text-white">{(avgClassical * 100).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Quantum:</span>
              <span className="text-purple-400">{(avgQuantum * 100).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Improvement:</span>
              <span className="text-green-400">{((avgQuantum - avgClassical) * 100).toFixed(1)}%</span>
            </div>
          </div>
        </div>

        <div className="bg-gray-800/30 rounded-lg p-4">
          <h3 className="text-white font-medium mb-3">Correlation Distribution</h3>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-gray-400">High (&gt;0.5):</span>
              <span className="text-red-400">
                {correlationData.filter(d => Math.abs(d.correlation) > 0.5).length}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Medium (0.2-0.5):</span>
              <span className="text-yellow-400">
                {correlationData.filter(d => Math.abs(d.correlation) > 0.2 && Math.abs(d.correlation) <= 0.5).length}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Low (&lt;0.2):</span>
              <span className="text-green-400">
                {correlationData.filter(d => Math.abs(d.correlation) <= 0.2).length}
              </span>
            </div>
          </div>
        </div>

        <div className="bg-gray-800/30 rounded-lg p-4">
          <h3 className="text-white font-medium mb-3">Quantum Enhancement</h3>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-gray-400">Positive:</span>
              <span className="text-green-400">
                {correlationData.filter(d => d.quantumCorrelation > d.correlation).length}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Neutral:</span>
              <span className="text-gray-400">
                {correlationData.filter(d => Math.abs(d.quantumCorrelation - d.correlation) < 0.01).length}
              </span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Negative:</span>
              <span className="text-red-400">
                {correlationData.filter(d => d.quantumCorrelation < d.correlation).length}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Legend */}
      <div className="mt-6 p-4 bg-gray-800/30 rounded-lg">
        <h3 className="text-white font-medium mb-3">Color Legend</h3>
        <div className="flex items-center gap-6">
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-red-500 rounded"></div>
            <span className="text-sm text-gray-400">Negative Correlation</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-gray-500 rounded"></div>
            <span className="text-sm text-gray-400">No Correlation</span>
          </div>
          <div className="flex items-center gap-2">
            <div className="w-4 h-4 bg-green-500 rounded"></div>
            <span className="text-sm text-gray-400">Positive Correlation</span>
          </div>
        </div>
      </div>
    </div>
  );
} 