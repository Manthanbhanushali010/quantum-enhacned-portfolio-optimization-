'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  Brain, 
  TrendingUp, 
  Shield, 
  Zap, 
  BarChart3, 
  Target,
  Play,
  Users,
  Globe,
  Award
} from 'lucide-react'

import QuantumStatus from '@/components/QuantumStatus'
import OptimizationControls from '@/components/OptimizationControls'
import PortfolioAllocation from '@/components/PortfolioAllocation'
import QuantumCircuit from '@/components/QuantumCircuit'
import ProgressTracker from '@/components/ProgressTracker'
import MetricsDisplay from '@/components/MetricsDisplay'

export default function Home() {
  const [isDemoMode, setIsDemoMode] = useState(true)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    // Simulate loading time
    const timer = setTimeout(() => {
      setIsLoading(false)
    }, 2000)

    return () => clearTimeout(timer)
  }, [])

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center">
        <motion.div
          initial={{ opacity: 0, scale: 0.5 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5 }}
          className="text-center"
        >
          <div className="relative">
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
              className="w-16 h-16 border-4 border-purple-500 border-t-transparent rounded-full mx-auto mb-4"
            />
            <Brain className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 w-8 h-8 text-purple-500" />
          </div>
          <h1 className="text-2xl font-bold text-white mb-2">Quantum Portfolio Optimization</h1>
          <p className="text-gray-300">Initializing quantum algorithms...</p>
        </motion.div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      {/* Header */}
      <header className="bg-black/20 backdrop-blur-sm border-b border-purple-500/20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-3">
              <Brain className="w-8 h-8 text-purple-500" />
              <h1 className="text-xl font-bold text-white">Quantum Portfolio Optimizer</h1>
            </div>
            
            <div className="flex items-center space-x-4">
              {isDemoMode && (
                <div className="flex items-center space-x-2 bg-purple-500/20 px-3 py-1 rounded-full">
                  <Play className="w-4 h-4 text-purple-400" />
                  <span className="text-sm text-purple-300">Demo Mode</span>
                </div>
              )}
              
              <button
                onClick={() => setIsDemoMode(!isDemoMode)}
                className="bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded-lg transition-colors"
              >
                {isDemoMode ? 'Switch to Live' : 'Switch to Demo'}
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="py-12 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <h2 className="text-4xl md:text-6xl font-bold text-white mb-6">
              The Future of
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-400">
                {" "}Portfolio Optimization
              </span>
            </h2>
            <p className="text-xl text-gray-300 mb-8 max-w-3xl mx-auto">
              Leverage the power of quantum computing to achieve superior portfolio performance 
              with advanced risk management and real-time optimization.
            </p>
            
            <div className="flex flex-wrap justify-center gap-4 mb-12">
              <div className="flex items-center space-x-2 bg-purple-500/20 px-4 py-2 rounded-lg">
                <Zap className="w-5 h-5 text-purple-400" />
                <span className="text-purple-300">Quantum Algorithms</span>
              </div>
              <div className="flex items-center space-x-2 bg-blue-500/20 px-4 py-2 rounded-lg">
                <Shield className="w-5 h-5 text-blue-400" />
                <span className="text-blue-300">Risk Management</span>
              </div>
              <div className="flex items-center space-x-2 bg-green-500/20 px-4 py-2 rounded-lg">
                <TrendingUp className="w-5 h-5 text-green-400" />
                <span className="text-green-300">Real-time Analytics</span>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Features Grid */}
      <section className="py-12 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.1 }}
              className="bg-black/20 backdrop-blur-sm border border-purple-500/20 rounded-xl p-6"
            >
              <Brain className="w-12 h-12 text-purple-500 mb-4" />
              <h3 className="text-xl font-semibold text-white mb-2">Quantum Computing</h3>
              <p className="text-gray-300">
                Advanced quantum algorithms for portfolio optimization and risk assessment.
              </p>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.2 }}
              className="bg-black/20 backdrop-blur-sm border border-purple-500/20 rounded-xl p-6"
            >
              <BarChart3 className="w-12 h-12 text-blue-500 mb-4" />
              <h3 className="text-xl font-semibold text-white mb-2">Real-time Analytics</h3>
              <p className="text-gray-300">
                Live portfolio monitoring with advanced data visualizations and insights.
              </p>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.3 }}
              className="bg-black/20 backdrop-blur-sm border border-purple-500/20 rounded-xl p-6"
            >
              <Shield className="w-12 h-12 text-green-500 mb-4" />
              <h3 className="text-xl font-semibold text-white mb-2">Enterprise Security</h3>
              <p className="text-gray-300">
                Bank-grade security with OAuth 2.0, encryption, and compliance features.
              </p>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.4 }}
              className="bg-black/20 backdrop-blur-sm border border-purple-500/20 rounded-xl p-6"
            >
              <Target className="w-12 h-12 text-pink-500 mb-4" />
              <h3 className="text-xl font-semibold text-white mb-2">Smart Optimization</h3>
              <p className="text-gray-300">
                AI-powered portfolio optimization with multiple strategies and constraints.
              </p>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.5 }}
              className="bg-black/20 backdrop-blur-sm border border-purple-500/20 rounded-xl p-6"
            >
              <Globe className="w-12 h-12 text-yellow-500 mb-4" />
              <h3 className="text-xl font-semibold text-white mb-2">Global Markets</h3>
              <p className="text-gray-300">
                Access to global market data with real-time feeds and analysis.
              </p>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.6 }}
              className="bg-black/20 backdrop-blur-sm border border-purple-500/20 rounded-xl p-6"
            >
              <Award className="w-12 h-12 text-indigo-500 mb-4" />
              <h3 className="text-xl font-semibold text-white mb-2">Performance Tracking</h3>
              <p className="text-gray-300">
                Comprehensive performance metrics and benchmarking capabilities.
              </p>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Main Dashboard */}
      <section className="py-12 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.7 }}
            className="text-center mb-12"
          >
            <h2 className="text-3xl font-bold text-white mb-4">Live Dashboard</h2>
            <p className="text-gray-300">
              Experience the power of quantum-enhanced portfolio optimization in real-time
            </p>
          </motion.div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
            {/* Quantum Status */}
            <div className="lg:col-span-1">
              <QuantumStatus />
            </div>

            {/* Optimization Controls */}
            <div className="lg:col-span-2">
              <OptimizationControls />
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            {/* Portfolio Allocation */}
            <div>
              <PortfolioAllocation />
            </div>

            {/* Quantum Circuit */}
            <div>
              <QuantumCircuit />
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            {/* Progress Tracker */}
            <div>
              <ProgressTracker />
            </div>

            {/* Metrics Display */}
            <div>
              <MetricsDisplay />
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-black/20 border-t border-purple-500/20 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <div className="flex justify-center items-center space-x-2 mb-4">
              <Brain className="w-6 h-6 text-purple-500" />
              <span className="text-white font-semibold">Quantum Portfolio Optimizer</span>
            </div>
            <p className="text-gray-400 mb-4">
              The future of portfolio optimization powered by quantum computing
            </p>
            <div className="flex justify-center space-x-6 text-sm text-gray-400">
              <span>© 2024 Quantum Portfolio Optimization</span>
              <span>•</span>
              <span>Privacy Policy</span>
              <span>•</span>
              <span>Terms of Service</span>
              <span>•</span>
              <span>Documentation</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}
