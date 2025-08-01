'use client';

import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Zap, Cpu, BarChart3, Settings, Activity, TrendingUp, Target } from 'lucide-react';
import QuantumStatus from '@/components/QuantumStatus';
import OptimizationControls from '@/components/OptimizationControls';
import PortfolioAllocation from '@/components/PortfolioAllocation';
import QuantumCircuit from '@/components/QuantumCircuit';
import ProgressTracker from '@/components/ProgressTracker';
import MetricsDisplay from '@/components/MetricsDisplay';
import QuantumCircuitDiagram from '@/components/QuantumCircuitDiagram';
import PortfolioAllocationChart from '@/components/PortfolioAllocationChart';
import RiskReturnScatterPlot from '@/components/RiskReturnScatterPlot';
import CorrelationHeatmap from '@/components/CorrelationHeatmap';

export default function Home() {
  const [activeTab, setActiveTab] = useState('dashboard');

  const tabs = [
    { id: 'dashboard', label: 'Dashboard', icon: BarChart3 },
    { id: 'quantum', label: 'Quantum Status', icon: Cpu },
    { id: 'controls', label: 'Controls', icon: Settings },
    { id: 'portfolio', label: 'Portfolio', icon: TrendingUp },
    { id: 'circuit', label: 'Circuit', icon: Zap },
    { id: 'progress', label: 'Progress', icon: Activity },
    { id: 'advanced-circuit', label: 'Advanced Circuit', icon: Zap },
    { id: 'allocation-chart', label: 'Allocation Chart', icon: TrendingUp },
    { id: 'risk-return', label: 'Risk-Return', icon: Target },
    { id: 'correlation', label: 'Correlation', icon: TrendingUp },
  ];

  const renderContent = () => {
    switch (activeTab) {
      case 'dashboard':
        return (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <QuantumStatus />
              <OptimizationControls />
            </div>
            <MetricsDisplay />
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <PortfolioAllocation />
              <ProgressTracker />
            </div>
          </div>
        );
      case 'quantum':
        return <QuantumStatus />;
      case 'controls':
        return <OptimizationControls />;
      case 'portfolio':
        return <PortfolioAllocation />;
      case 'circuit':
        return <QuantumCircuit />;
      case 'progress':
        return <ProgressTracker />;
      case 'advanced-circuit':
        return <QuantumCircuitDiagram />;
      case 'allocation-chart':
        return <PortfolioAllocationChart />;
      case 'risk-return':
        return <RiskReturnScatterPlot />;
      case 'correlation':
        return <CorrelationHeatmap />;
      default:
        return <MetricsDisplay />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-950">
      {/* Quantum-inspired background effects */}
      <div className="fixed inset-0 pointer-events-none">
        <div className="absolute top-0 left-0 w-96 h-96 bg-gradient-to-r from-blue-500/10 to-purple-500/10 rounded-full blur-3xl quantum-pulse"></div>
        <div className="absolute top-1/2 right-0 w-80 h-80 bg-gradient-to-r from-pink-500/10 to-red-500/10 rounded-full blur-3xl quantum-pulse" style={{ animationDelay: '2s' }}></div>
        <div className="absolute bottom-0 left-1/2 w-64 h-64 bg-gradient-to-r from-cyan-500/10 to-blue-500/10 rounded-full blur-2xl quantum-pulse" style={{ animationDelay: '4s' }}></div>
      </div>

      {/* Header */}
      <header className="relative z-10 bg-gray-900/50 backdrop-blur-sm border-b border-gray-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-gradient-to-r from-blue-500 to-purple-600">
                <Zap className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-white">Quantum Portfolio Optimizer</h1>
                <p className="text-sm text-gray-400">Advanced AI-powered portfolio optimization</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <div className="hidden md:flex items-center gap-2 text-sm text-gray-400">
                <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
                <span>Quantum System Online</span>
              </div>
              <div className="text-sm text-gray-400">
                {new Date().toLocaleDateString('en-US', { 
                  weekday: 'long', 
                  year: 'numeric', 
                  month: 'long', 
                  day: 'numeric' 
                })}
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <nav className="relative z-10 bg-gray-900/30 backdrop-blur-sm border-b border-gray-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8 overflow-x-auto">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <motion.button
                  key={tab.id}
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-all duration-300 ${
                    activeTab === tab.id
                      ? 'border-blue-500 text-blue-400'
                      : 'border-transparent text-gray-400 hover:text-gray-300 hover:border-gray-600'
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  {tab.label}
                </motion.button>
              );
            })}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <motion.div
          key={activeTab}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
        >
          {renderContent()}
        </motion.div>
      </main>

      {/* Footer */}
      <footer className="relative z-10 bg-gray-900/50 backdrop-blur-sm border-t border-gray-800 mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="text-sm text-gray-400">
              © 2024 Quantum Portfolio Optimizer. Powered by quantum computing algorithms.
            </div>
            <div className="flex items-center gap-4 text-sm text-gray-400">
              <span>Version 1.0.0</span>
              <span>•</span>
              <span>Quantum Enhanced</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}

                })}
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <nav className="relative z-10 bg-gray-900/30 backdrop-blur-sm border-b border-gray-800">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex space-x-8 overflow-x-auto">
            {tabs.map((tab) => {
              const Icon = tab.icon;
              return (
                <motion.button
                  key={tab.id}
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-all duration-300 ${
                    activeTab === tab.id
                      ? 'border-blue-500 text-blue-400'
                      : 'border-transparent text-gray-400 hover:text-gray-300 hover:border-gray-600'
                  }`}
                >
                  <Icon className="w-4 h-4" />
                  {tab.label}
                </motion.button>
              );
            })}
          </div>
        </div>
      </nav>

      {/* Main Content */}
      <main className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <motion.div
          key={activeTab}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
        >
          {renderContent()}
        </motion.div>
      </main>

      {/* Footer */}
      <footer className="relative z-10 bg-gray-900/50 backdrop-blur-sm border-t border-gray-800 mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="text-sm text-gray-400">
              © 2024 Quantum Portfolio Optimizer. Powered by quantum computing algorithms.
            </div>
            <div className="flex items-center gap-4 text-sm text-gray-400">
              <span>Version 1.0.0</span>
              <span>•</span>
              <span>Quantum Enhanced</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}
