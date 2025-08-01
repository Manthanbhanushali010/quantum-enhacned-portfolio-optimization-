'use client';

import React, { useState } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { Settings, Target, Shield, Leaf, Clock, RefreshCw } from 'lucide-react';
import { motion } from 'framer-motion';

export default function OptimizationControls() {
  const { appState, sendMessage } = useWebSocket();
  const { controls } = appState;
  const [localControls, setLocalControls] = useState(controls);

  const handleControlChange = (key: keyof typeof controls, value: number) => {
    const newControls = { ...localControls, [key]: value };
    setLocalControls(newControls);
    
    // In a real app, this would send the update to the server
    sendMessage({
      type: 'optimization_progress',
      data: {
        step: 0,
        totalSteps: 0,
        currentStep: 'Updating controls...',
        progress: 0,
        estimatedTimeRemaining: 0,
        status: 'running',
      },
      timestamp: new Date(),
    });
  };

  const controlItems = [
    {
      key: 'riskTolerance' as keyof typeof controls,
      label: 'Risk Tolerance',
      value: localControls.riskTolerance,
      min: 0,
      max: 100,
      step: 1,
      icon: Shield,
      color: 'from-red-400 to-orange-500',
      description: 'Conservative to Aggressive',
      unit: '%',
    },
    {
      key: 'targetReturn' as keyof typeof controls,
      label: 'Target Return',
      value: localControls.targetReturn,
      min: 0,
      max: 20,
      step: 0.5,
      icon: Target,
      color: 'from-green-400 to-emerald-500',
      description: 'Annual return target',
      unit: '%',
    },
    {
      key: 'esgWeight' as keyof typeof controls,
      label: 'ESG Weight',
      value: localControls.esgWeight,
      min: 0,
      max: 100,
      step: 1,
      icon: Leaf,
      color: 'from-teal-400 to-cyan-500',
      description: 'Environmental, Social, Governance',
      unit: '%',
    },
    {
      key: 'maxDrawdown' as keyof typeof controls,
      label: 'Max Drawdown',
      value: localControls.maxDrawdown,
      min: 5,
      max: 30,
      step: 1,
      icon: Shield,
      color: 'from-purple-400 to-pink-500',
      description: 'Maximum portfolio decline',
      unit: '%',
    },
    {
      key: 'timeHorizon' as keyof typeof controls,
      label: 'Time Horizon',
      value: localControls.timeHorizon,
      min: 1,
      max: 60,
      step: 1,
      icon: Clock,
      color: 'from-blue-400 to-indigo-500',
      description: 'Investment period',
      unit: 'months',
    },
    {
      key: 'rebalanceFrequency' as keyof typeof controls,
      label: 'Rebalance Frequency',
      value: localControls.rebalanceFrequency,
      min: 7,
      max: 90,
      step: 1,
      icon: RefreshCw,
      color: 'from-yellow-400 to-orange-500',
      description: 'Portfolio rebalancing',
      unit: 'days',
    },
  ];

  const handleOptimize = () => {
    sendMessage({
      type: 'optimization_progress',
      data: {
        step: 1,
        totalSteps: 10,
        currentStep: 'Initializing quantum optimization...',
        progress: 10,
        estimatedTimeRemaining: 120,
        status: 'running',
      },
      timestamp: new Date(),
    });
  };

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-blue-400 to-purple-500">
            <Settings className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Optimization Controls</h2>
        </div>
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleOptimize}
          className="px-6 py-2 bg-gradient-to-r from-green-500 to-emerald-600 text-white rounded-lg font-medium hover:from-green-600 hover:to-emerald-700 transition-all duration-300"
        >
          Run Optimization
        </motion.button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {controlItems.map((item, index) => (
          <motion.div
            key={item.key}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: index * 0.1 }}
            className="space-y-4"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className={`p-2 rounded-lg bg-gradient-to-r ${item.color}`}>
                  <item.icon className="w-4 h-4 text-white" />
                </div>
                <div>
                  <h3 className="text-white font-medium">{item.label}</h3>
                  <p className="text-xs text-gray-400">{item.description}</p>
                </div>
              </div>
              <div className="text-right">
                <div className="text-lg font-bold text-white">
                  {item.value}{item.unit}
                </div>
              </div>
            </div>

            <div className="relative">
              <input
                type="range"
                min={item.min}
                max={item.max}
                step={item.step}
                value={item.value}
                onChange={(e) => handleControlChange(item.key, parseFloat(e.target.value))}
                className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer slider"
                style={{
                  background: `linear-gradient(to right, #3b82f6 0%, #3b82f6 ${(item.value - item.min) / (item.max - item.min) * 100}%, #374151 ${(item.value - item.min) / (item.max - item.min) * 100}%, #374151 100%)`
                }}
              />
              <div className="flex justify-between text-xs text-gray-400 mt-1">
                <span>{item.min}{item.unit}</span>
                <span>{item.max}{item.unit}</span>
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      <div className="mt-6 pt-4 border-t border-gray-800">
        <div className="flex items-center justify-between">
          <div className="text-sm text-gray-400">
            <span className="font-medium text-white">Current Configuration:</span>
            <br />
            Risk: {localControls.riskTolerance}% | Return: {localControls.targetReturn}% | ESG: {localControls.esgWeight}%
          </div>
          <div className="text-xs text-gray-500">
            Last updated: {new Date().toLocaleTimeString()}
          </div>
        </div>
      </div>

      <style jsx>{`
        .slider::-webkit-slider-thumb {
          appearance: none;
          height: 20px;
          width: 20px;
          border-radius: 50%;
          background: linear-gradient(135deg, #3b82f6, #8b5cf6);
          cursor: pointer;
          box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
        }
        
        .slider::-moz-range-thumb {
          height: 20px;
          width: 20px;
          border-radius: 50%;
          background: linear-gradient(135deg, #3b82f6, #8b5cf6);
          cursor: pointer;
          border: none;
          box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
        }
      `}</style>
    </div>
  );
} 

import React, { useState } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { Settings, Target, Shield, Leaf, Clock, RefreshCw } from 'lucide-react';
import { motion } from 'framer-motion';

export default function OptimizationControls() {
  const { appState, sendMessage } = useWebSocket();
  const { controls } = appState;
  const [localControls, setLocalControls] = useState(controls);

  const handleControlChange = (key: keyof typeof controls, value: number) => {
    const newControls = { ...localControls, [key]: value };
    setLocalControls(newControls);
    
    // In a real app, this would send the update to the server
    sendMessage({
      type: 'optimization_progress',
      data: {
        step: 0,
        totalSteps: 0,
        currentStep: 'Updating controls...',
        progress: 0,
        estimatedTimeRemaining: 0,
        status: 'running',
      },
      timestamp: new Date(),
    });
  };

  const controlItems = [
    {
      key: 'riskTolerance' as keyof typeof controls,
      label: 'Risk Tolerance',
      value: localControls.riskTolerance,
      min: 0,
      max: 100,
      step: 1,
      icon: Shield,
      color: 'from-red-400 to-orange-500',
      description: 'Conservative to Aggressive',
      unit: '%',
    },
    {
      key: 'targetReturn' as keyof typeof controls,
      label: 'Target Return',
      value: localControls.targetReturn,
      min: 0,
      max: 20,
      step: 0.5,
      icon: Target,
      color: 'from-green-400 to-emerald-500',
      description: 'Annual return target',
      unit: '%',
    },
    {
      key: 'esgWeight' as keyof typeof controls,
      label: 'ESG Weight',
      value: localControls.esgWeight,
      min: 0,
      max: 100,
      step: 1,
      icon: Leaf,
      color: 'from-teal-400 to-cyan-500',
      description: 'Environmental, Social, Governance',
      unit: '%',
    },
    {
      key: 'maxDrawdown' as keyof typeof controls,
      label: 'Max Drawdown',
      value: localControls.maxDrawdown,
      min: 5,
      max: 30,
      step: 1,
      icon: Shield,
      color: 'from-purple-400 to-pink-500',
      description: 'Maximum portfolio decline',
      unit: '%',
    },
    {
      key: 'timeHorizon' as keyof typeof controls,
      label: 'Time Horizon',
      value: localControls.timeHorizon,
      min: 1,
      max: 60,
      step: 1,
      icon: Clock,
      color: 'from-blue-400 to-indigo-500',
      description: 'Investment period',
      unit: 'months',
    },
    {
      key: 'rebalanceFrequency' as keyof typeof controls,
      label: 'Rebalance Frequency',
      value: localControls.rebalanceFrequency,
      min: 7,
      max: 90,
      step: 1,
      icon: RefreshCw,
      color: 'from-yellow-400 to-orange-500',
      description: 'Portfolio rebalancing',
      unit: 'days',
    },
  ];

  const handleOptimize = () => {
    sendMessage({
      type: 'optimization_progress',
      data: {
        step: 1,
        totalSteps: 10,
        currentStep: 'Initializing quantum optimization...',
        progress: 10,
        estimatedTimeRemaining: 120,
        status: 'running',
      },
      timestamp: new Date(),
    });
  };

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-blue-400 to-purple-500">
            <Settings className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Optimization Controls</h2>
        </div>
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleOptimize}
          className="px-6 py-2 bg-gradient-to-r from-green-500 to-emerald-600 text-white rounded-lg font-medium hover:from-green-600 hover:to-emerald-700 transition-all duration-300"
        >
          Run Optimization
        </motion.button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {controlItems.map((item, index) => (
          <motion.div
            key={item.key}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: index * 0.1 }}
            className="space-y-4"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className={`p-2 rounded-lg bg-gradient-to-r ${item.color}`}>
                  <item.icon className="w-4 h-4 text-white" />
                </div>
                <div>
                  <h3 className="text-white font-medium">{item.label}</h3>
                  <p className="text-xs text-gray-400">{item.description}</p>
                </div>
              </div>
              <div className="text-right">
                <div className="text-lg font-bold text-white">
                  {item.value}{item.unit}
                </div>
              </div>
            </div>

            <div className="relative">
              <input
                type="range"
                min={item.min}
                max={item.max}
                step={item.step}
                value={item.value}
                onChange={(e) => handleControlChange(item.key, parseFloat(e.target.value))}
                className="w-full h-2 bg-gray-700 rounded-lg appearance-none cursor-pointer slider"
                style={{
                  background: `linear-gradient(to right, #3b82f6 0%, #3b82f6 ${(item.value - item.min) / (item.max - item.min) * 100}%, #374151 ${(item.value - item.min) / (item.max - item.min) * 100}%, #374151 100%)`
                }}
              />
              <div className="flex justify-between text-xs text-gray-400 mt-1">
                <span>{item.min}{item.unit}</span>
                <span>{item.max}{item.unit}</span>
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      <div className="mt-6 pt-4 border-t border-gray-800">
        <div className="flex items-center justify-between">
          <div className="text-sm text-gray-400">
            <span className="font-medium text-white">Current Configuration:</span>
            <br />
            Risk: {localControls.riskTolerance}% | Return: {localControls.targetReturn}% | ESG: {localControls.esgWeight}%
          </div>
          <div className="text-xs text-gray-500">
            Last updated: {new Date().toLocaleTimeString()}
          </div>
        </div>
      </div>

      <style jsx>{`
        .slider::-webkit-slider-thumb {
          appearance: none;
          height: 20px;
          width: 20px;
          border-radius: 50%;
          background: linear-gradient(135deg, #3b82f6, #8b5cf6);
          cursor: pointer;
          box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
        }
        
        .slider::-moz-range-thumb {
          height: 20px;
          width: 20px;
          border-radius: 50%;
          background: linear-gradient(135deg, #3b82f6, #8b5cf6);
          cursor: pointer;
          border: none;
          box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
        }
      `}</style>
    </div>
  );
} 