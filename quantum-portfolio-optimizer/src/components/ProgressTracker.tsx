'use client';

import React, { useState, useEffect } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { Activity, CheckCircle, Clock, AlertCircle, Play, Pause, RotateCcw } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

// Mock optimization steps
const optimizationSteps = [
  'Initializing quantum environment...',
  'Loading historical market data...',
  'Calculating covariance matrices...',
  'Setting up quantum variational circuits...',
  'Running quantum optimization algorithm...',
  'Processing quantum measurements...',
  'Analyzing portfolio efficiency...',
  'Calculating risk metrics...',
  'Generating ESG scores...',
  'Finalizing optimal allocation...',
];

export default function ProgressTracker() {
  const { appState } = useWebSocket();
  const { progress } = appState;
  const [currentStep, setCurrentStep] = useState(0);
  const [isRunning, setIsRunning] = useState(false);
  const [timeElapsed, setTimeElapsed] = useState(0);
  const [estimatedTime, setEstimatedTime] = useState(120);

  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (isRunning && progress.status === 'running') {
      interval = setInterval(() => {
        setTimeElapsed(prev => prev + 1);
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [isRunning, progress.status]);

  useEffect(() => {
    if (progress.status === 'running') {
      setIsRunning(true);
      setCurrentStep(progress.step);
      setEstimatedTime(progress.estimatedTimeRemaining);
    } else if (progress.status === 'completed') {
      setIsRunning(false);
      setCurrentStep(optimizationSteps.length - 1);
    } else if (progress.status === 'error') {
      setIsRunning(false);
    }
  }, [progress]);

  const getStatusIcon = (stepIndex: number) => {
    if (stepIndex < currentStep) {
      return <CheckCircle className="w-5 h-5 text-green-400" />;
    } else if (stepIndex === currentStep && isRunning) {
      return <Activity className="w-5 h-5 text-blue-400 animate-pulse" />;
    } else if (stepIndex === currentStep && progress.status === 'error') {
      return <AlertCircle className="w-5 h-5 text-red-400" />;
    } else {
      return <Clock className="w-5 h-5 text-gray-400" />;
    }
  };

  const getStatusColor = (stepIndex: number) => {
    if (stepIndex < currentStep) {
      return 'border-green-500 bg-green-500/10';
    } else if (stepIndex === currentStep && isRunning) {
      return 'border-blue-500 bg-blue-500/10';
    } else if (stepIndex === currentStep && progress.status === 'error') {
      return 'border-red-500 bg-red-500/10';
    } else {
      return 'border-gray-600 bg-gray-600/10';
    }
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const handleStart = () => {
    setIsRunning(true);
    setTimeElapsed(0);
    setCurrentStep(0);
  };

  const handlePause = () => {
    setIsRunning(false);
  };

  const handleReset = () => {
    setIsRunning(false);
    setTimeElapsed(0);
    setCurrentStep(0);
  };

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-blue-400 to-purple-500">
            <Activity className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Optimization Progress</h2>
        </div>
        <div className="flex items-center gap-2">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={isRunning ? handlePause : handleStart}
            className="p-2 rounded-lg bg-gradient-to-r from-green-500 to-emerald-600 text-white hover:from-green-600 hover:to-emerald-700"
          >
            {isRunning ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
          </motion.button>
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={handleReset}
            className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50"
          >
            <RotateCcw className="w-4 h-4" />
          </motion.button>
        </div>
      </div>

      {/* Progress Overview */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="bg-gray-800/50 rounded-lg p-4">
          <div className="text-2xl font-bold text-white">{currentStep + 1}</div>
          <div className="text-sm text-gray-400">Current Step</div>
        </div>
        <div className="bg-gray-800/50 rounded-lg p-4">
          <div className="text-2xl font-bold text-white">{formatTime(timeElapsed)}</div>
          <div className="text-sm text-gray-400">Time Elapsed</div>
        </div>
        <div className="bg-gray-800/50 rounded-lg p-4">
          <div className="text-2xl font-bold text-white">{formatTime(estimatedTime)}</div>
          <div className="text-sm text-gray-400">Estimated Time</div>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="mb-6">
        <div className="flex justify-between text-sm text-gray-400 mb-2">
          <span>Overall Progress</span>
          <span>{Math.round(((currentStep + 1) / optimizationSteps.length) * 100)}%</span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-3">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${((currentStep + 1) / optimizationSteps.length) * 100}%` }}
            transition={{ duration: 0.8, ease: "easeOut" }}
            className="bg-gradient-to-r from-blue-500 to-purple-600 h-3 rounded-full"
          />
        </div>
      </div>

      {/* Steps List */}
      <div className="space-y-3">
        {optimizationSteps.map((step, index) => (
          <motion.div
            key={index}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: index * 0.1 }}
            className={`flex items-center gap-4 p-3 rounded-lg border transition-all duration-300 ${
              getStatusColor(index)
            }`}
          >
            <div className="flex-shrink-0">
              {getStatusIcon(index)}
            </div>
            <div className="flex-1">
              <div className="text-white font-medium">{step}</div>
              {index === currentStep && isRunning && (
                <div className="text-sm text-blue-400 mt-1">
                  Processing... {Math.round((timeElapsed / estimatedTime) * 100)}% complete
                </div>
              )}
              {index === currentStep && progress.status === 'error' && (
                <div className="text-sm text-red-400 mt-1">
                  Error: {progress.error || 'Unknown error occurred'}
                </div>
              )}
            </div>
            {index === currentStep && isRunning && (
              <div className="flex-shrink-0">
                <motion.div
                  animate={{ rotate: 360 }}
                  transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
                  className="w-4 h-4 border-2 border-blue-400 border-t-transparent rounded-full"
                />
              </div>
            )}
          </motion.div>
        ))}
      </div>

      {/* Current Step Details */}
      <AnimatePresence>
        {currentStep < optimizationSteps.length && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="mt-6 p-4 bg-gray-800/30 rounded-lg border border-gray-700"
          >
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-white font-medium mb-1">Current Operation</h3>
                <p className="text-sm text-gray-300">{optimizationSteps[currentStep]}</p>
              </div>
              <div className="text-right">
                <div className="text-sm text-gray-400">
                  Step {currentStep + 1} of {optimizationSteps.length}
                </div>
                <div className="text-xs text-gray-500">
                  {isRunning ? 'In Progress' : progress.status}
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Status Summary */}
      <div className="mt-6 pt-4 border-t border-gray-800">
        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center gap-2">
            <div className={`w-2 h-2 rounded-full ${
              progress.status === 'running' ? 'bg-green-400 animate-pulse' :
              progress.status === 'completed' ? 'bg-green-400' :
              progress.status === 'error' ? 'bg-red-400' : 'bg-gray-400'
            }`} />
            <span className="text-gray-400">
              Status: <span className="text-white capitalize">{progress.status}</span>
            </span>
          </div>
          <div className="text-gray-500">
            Last updated: {new Date().toLocaleTimeString()}
          </div>
        </div>
      </div>
    </div>
  );
} 

import React, { useState, useEffect } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { Activity, CheckCircle, Clock, AlertCircle, Play, Pause, RotateCcw } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

// Mock optimization steps
const optimizationSteps = [
  'Initializing quantum environment...',
  'Loading historical market data...',
  'Calculating covariance matrices...',
  'Setting up quantum variational circuits...',
  'Running quantum optimization algorithm...',
  'Processing quantum measurements...',
  'Analyzing portfolio efficiency...',
  'Calculating risk metrics...',
  'Generating ESG scores...',
  'Finalizing optimal allocation...',
];

export default function ProgressTracker() {
  const { appState } = useWebSocket();
  const { progress } = appState;
  const [currentStep, setCurrentStep] = useState(0);
  const [isRunning, setIsRunning] = useState(false);
  const [timeElapsed, setTimeElapsed] = useState(0);
  const [estimatedTime, setEstimatedTime] = useState(120);

  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (isRunning && progress.status === 'running') {
      interval = setInterval(() => {
        setTimeElapsed(prev => prev + 1);
      }, 1000);
    }
    return () => clearInterval(interval);
  }, [isRunning, progress.status]);

  useEffect(() => {
    if (progress.status === 'running') {
      setIsRunning(true);
      setCurrentStep(progress.step);
      setEstimatedTime(progress.estimatedTimeRemaining);
    } else if (progress.status === 'completed') {
      setIsRunning(false);
      setCurrentStep(optimizationSteps.length - 1);
    } else if (progress.status === 'error') {
      setIsRunning(false);
    }
  }, [progress]);

  const getStatusIcon = (stepIndex: number) => {
    if (stepIndex < currentStep) {
      return <CheckCircle className="w-5 h-5 text-green-400" />;
    } else if (stepIndex === currentStep && isRunning) {
      return <Activity className="w-5 h-5 text-blue-400 animate-pulse" />;
    } else if (stepIndex === currentStep && progress.status === 'error') {
      return <AlertCircle className="w-5 h-5 text-red-400" />;
    } else {
      return <Clock className="w-5 h-5 text-gray-400" />;
    }
  };

  const getStatusColor = (stepIndex: number) => {
    if (stepIndex < currentStep) {
      return 'border-green-500 bg-green-500/10';
    } else if (stepIndex === currentStep && isRunning) {
      return 'border-blue-500 bg-blue-500/10';
    } else if (stepIndex === currentStep && progress.status === 'error') {
      return 'border-red-500 bg-red-500/10';
    } else {
      return 'border-gray-600 bg-gray-600/10';
    }
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const handleStart = () => {
    setIsRunning(true);
    setTimeElapsed(0);
    setCurrentStep(0);
  };

  const handlePause = () => {
    setIsRunning(false);
  };

  const handleReset = () => {
    setIsRunning(false);
    setTimeElapsed(0);
    setCurrentStep(0);
  };

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-blue-400 to-purple-500">
            <Activity className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Optimization Progress</h2>
        </div>
        <div className="flex items-center gap-2">
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={isRunning ? handlePause : handleStart}
            className="p-2 rounded-lg bg-gradient-to-r from-green-500 to-emerald-600 text-white hover:from-green-600 hover:to-emerald-700"
          >
            {isRunning ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
          </motion.button>
          <motion.button
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            onClick={handleReset}
            className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50"
          >
            <RotateCcw className="w-4 h-4" />
          </motion.button>
        </div>
      </div>

      {/* Progress Overview */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="bg-gray-800/50 rounded-lg p-4">
          <div className="text-2xl font-bold text-white">{currentStep + 1}</div>
          <div className="text-sm text-gray-400">Current Step</div>
        </div>
        <div className="bg-gray-800/50 rounded-lg p-4">
          <div className="text-2xl font-bold text-white">{formatTime(timeElapsed)}</div>
          <div className="text-sm text-gray-400">Time Elapsed</div>
        </div>
        <div className="bg-gray-800/50 rounded-lg p-4">
          <div className="text-2xl font-bold text-white">{formatTime(estimatedTime)}</div>
          <div className="text-sm text-gray-400">Estimated Time</div>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="mb-6">
        <div className="flex justify-between text-sm text-gray-400 mb-2">
          <span>Overall Progress</span>
          <span>{Math.round(((currentStep + 1) / optimizationSteps.length) * 100)}%</span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-3">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${((currentStep + 1) / optimizationSteps.length) * 100}%` }}
            transition={{ duration: 0.8, ease: "easeOut" }}
            className="bg-gradient-to-r from-blue-500 to-purple-600 h-3 rounded-full"
          />
        </div>
      </div>

      {/* Steps List */}
      <div className="space-y-3">
        {optimizationSteps.map((step, index) => (
          <motion.div
            key={index}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: index * 0.1 }}
            className={`flex items-center gap-4 p-3 rounded-lg border transition-all duration-300 ${
              getStatusColor(index)
            }`}
          >
            <div className="flex-shrink-0">
              {getStatusIcon(index)}
            </div>
            <div className="flex-1">
              <div className="text-white font-medium">{step}</div>
              {index === currentStep && isRunning && (
                <div className="text-sm text-blue-400 mt-1">
                  Processing... {Math.round((timeElapsed / estimatedTime) * 100)}% complete
                </div>
              )}
              {index === currentStep && progress.status === 'error' && (
                <div className="text-sm text-red-400 mt-1">
                  Error: {progress.error || 'Unknown error occurred'}
                </div>
              )}
            </div>
            {index === currentStep && isRunning && (
              <div className="flex-shrink-0">
                <motion.div
                  animate={{ rotate: 360 }}
                  transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
                  className="w-4 h-4 border-2 border-blue-400 border-t-transparent rounded-full"
                />
              </div>
            )}
          </motion.div>
        ))}
      </div>

      {/* Current Step Details */}
      <AnimatePresence>
        {currentStep < optimizationSteps.length && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="mt-6 p-4 bg-gray-800/30 rounded-lg border border-gray-700"
          >
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-white font-medium mb-1">Current Operation</h3>
                <p className="text-sm text-gray-300">{optimizationSteps[currentStep]}</p>
              </div>
              <div className="text-right">
                <div className="text-sm text-gray-400">
                  Step {currentStep + 1} of {optimizationSteps.length}
                </div>
                <div className="text-xs text-gray-500">
                  {isRunning ? 'In Progress' : progress.status}
                </div>
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Status Summary */}
      <div className="mt-6 pt-4 border-t border-gray-800">
        <div className="flex items-center justify-between text-sm">
          <div className="flex items-center gap-2">
            <div className={`w-2 h-2 rounded-full ${
              progress.status === 'running' ? 'bg-green-400 animate-pulse' :
              progress.status === 'completed' ? 'bg-green-400' :
              progress.status === 'error' ? 'bg-red-400' : 'bg-gray-400'
            }`} />
            <span className="text-gray-400">
              Status: <span className="text-white capitalize">{progress.status}</span>
            </span>
          </div>
          <div className="text-gray-500">
            Last updated: {new Date().toLocaleTimeString()}
          </div>
        </div>
      </div>
    </div>
  );
} 