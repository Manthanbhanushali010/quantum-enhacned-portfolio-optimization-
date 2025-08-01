'use client';

import React from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { Cpu, Zap, Thermometer, AlertTriangle, Wifi, WifiOff } from 'lucide-react';
import { motion } from 'framer-motion';

export default function QuantumStatus() {
  const { appState } = useWebSocket();
  const { quantumStatus } = appState;

  const statusItems = [
    {
      label: 'Qubits',
      value: quantumStatus.qubits,
      unit: '',
      icon: Cpu,
      color: 'from-cyan-400 to-blue-500',
      description: 'Active quantum bits',
    },
    {
      label: 'Coherence',
      value: quantumStatus.coherence.toFixed(1),
      unit: '%',
      icon: Zap,
      color: 'from-purple-400 to-pink-500',
      description: 'Quantum state stability',
    },
    {
      label: 'Gate Fidelity',
      value: quantumStatus.gateFidelity.toFixed(2),
      unit: '%',
      icon: Zap,
      color: 'from-green-400 to-emerald-500',
      description: 'Operation accuracy',
    },
    {
      label: 'Temperature',
      value: quantumStatus.temperature.toFixed(3),
      unit: 'K',
      icon: Thermometer,
      color: 'from-orange-400 to-red-500',
      description: 'System temperature',
    },
    {
      label: 'Error Rate',
      value: (quantumStatus.errorRate * 100).toFixed(3),
      unit: '%',
      icon: AlertTriangle,
      color: 'from-red-400 to-pink-500',
      description: 'Quantum error rate',
    },
  ];

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-semibold text-white">Quantum Computing Status</h2>
        <div className="flex items-center gap-2">
          {quantumStatus.isConnected ? (
            <Wifi className="w-5 h-5 text-green-400" />
          ) : (
            <WifiOff className="w-5 h-5 text-red-400" />
          )}
          <span className={`text-sm ${quantumStatus.isConnected ? 'text-green-400' : 'text-red-400'}`}>
            {quantumStatus.isConnected ? 'Connected' : 'Disconnected'}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {statusItems.map((item, index) => (
          <motion.div
            key={item.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="relative group"
          >
            <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-4 hover:border-gray-600 transition-all duration-300">
              <div className="flex items-center justify-between mb-3">
                <div className={`p-2 rounded-lg bg-gradient-to-r ${item.color}`}>
                  <item.icon className="w-5 h-5 text-white" />
                </div>
                <div className="text-right">
                  <div className="text-2xl font-bold text-white">
                    {item.value}{item.unit}
                  </div>
                  <div className="text-sm text-gray-400">{item.label}</div>
                </div>
              </div>
              
              <div className="text-xs text-gray-500 group-hover:text-gray-300 transition-colors">
                {item.description}
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      <div className="mt-6 pt-4 border-t border-gray-800">
        <div className="flex items-center justify-between text-sm text-gray-400">
          <span>Last Update</span>
          <span>{quantumStatus.lastUpdate.toLocaleTimeString()}</span>
        </div>
      </div>

      {/* Quantum-inspired background effects */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-0 left-0 w-32 h-32 bg-gradient-to-r from-cyan-500/10 to-blue-500/10 rounded-full blur-3xl"></div>
        <div className="absolute bottom-0 right-0 w-24 h-24 bg-gradient-to-r from-purple-500/10 to-pink-500/10 rounded-full blur-2xl"></div>
      </div>
    </div>
  );
} 

import React from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { Cpu, Zap, Thermometer, AlertTriangle, Wifi, WifiOff } from 'lucide-react';
import { motion } from 'framer-motion';

export default function QuantumStatus() {
  const { appState } = useWebSocket();
  const { quantumStatus } = appState;

  const statusItems = [
    {
      label: 'Qubits',
      value: quantumStatus.qubits,
      unit: '',
      icon: Cpu,
      color: 'from-cyan-400 to-blue-500',
      description: 'Active quantum bits',
    },
    {
      label: 'Coherence',
      value: quantumStatus.coherence.toFixed(1),
      unit: '%',
      icon: Zap,
      color: 'from-purple-400 to-pink-500',
      description: 'Quantum state stability',
    },
    {
      label: 'Gate Fidelity',
      value: quantumStatus.gateFidelity.toFixed(2),
      unit: '%',
      icon: Zap,
      color: 'from-green-400 to-emerald-500',
      description: 'Operation accuracy',
    },
    {
      label: 'Temperature',
      value: quantumStatus.temperature.toFixed(3),
      unit: 'K',
      icon: Thermometer,
      color: 'from-orange-400 to-red-500',
      description: 'System temperature',
    },
    {
      label: 'Error Rate',
      value: (quantumStatus.errorRate * 100).toFixed(3),
      unit: '%',
      icon: AlertTriangle,
      color: 'from-red-400 to-pink-500',
      description: 'Quantum error rate',
    },
  ];

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-semibold text-white">Quantum Computing Status</h2>
        <div className="flex items-center gap-2">
          {quantumStatus.isConnected ? (
            <Wifi className="w-5 h-5 text-green-400" />
          ) : (
            <WifiOff className="w-5 h-5 text-red-400" />
          )}
          <span className={`text-sm ${quantumStatus.isConnected ? 'text-green-400' : 'text-red-400'}`}>
            {quantumStatus.isConnected ? 'Connected' : 'Disconnected'}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {statusItems.map((item, index) => (
          <motion.div
            key={item.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="relative group"
          >
            <div className="bg-gray-800/50 border border-gray-700 rounded-lg p-4 hover:border-gray-600 transition-all duration-300">
              <div className="flex items-center justify-between mb-3">
                <div className={`p-2 rounded-lg bg-gradient-to-r ${item.color}`}>
                  <item.icon className="w-5 h-5 text-white" />
                </div>
                <div className="text-right">
                  <div className="text-2xl font-bold text-white">
                    {item.value}{item.unit}
                  </div>
                  <div className="text-sm text-gray-400">{item.label}</div>
                </div>
              </div>
              
              <div className="text-xs text-gray-500 group-hover:text-gray-300 transition-colors">
                {item.description}
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      <div className="mt-6 pt-4 border-t border-gray-800">
        <div className="flex items-center justify-between text-sm text-gray-400">
          <span>Last Update</span>
          <span>{quantumStatus.lastUpdate.toLocaleTimeString()}</span>
        </div>
      </div>

      {/* Quantum-inspired background effects */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-0 left-0 w-32 h-32 bg-gradient-to-r from-cyan-500/10 to-blue-500/10 rounded-full blur-3xl"></div>
        <div className="absolute bottom-0 right-0 w-24 h-24 bg-gradient-to-r from-purple-500/10 to-pink-500/10 rounded-full blur-2xl"></div>
      </div>
    </div>
  );
} 