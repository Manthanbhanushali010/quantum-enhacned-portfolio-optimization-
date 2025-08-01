'use client';

import React, { useState, useEffect } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { Zap, Cpu, ArrowRight, Play, Pause, RotateCcw } from 'lucide-react';
import { motion } from 'framer-motion';

// Mock quantum circuit data
const mockCircuit = {
  qubits: 8,
  depth: 12,
  gates: [
    { type: 'H', qubit: 0, position: { x: 0, y: 0 } },
    { type: 'H', qubit: 1, position: { x: 0, y: 1 } },
    { type: 'CNOT', qubit: 0, targetQubit: 1, position: { x: 1, y: 0 } },
    { type: 'RX', qubit: 2, angle: Math.PI / 4, position: { x: 2, y: 2 } },
    { type: 'RY', qubit: 3, angle: Math.PI / 3, position: { x: 2, y: 3 } },
    { type: 'SWAP', qubit: 1, targetQubit: 2, position: { x: 3, y: 1 } },
    { type: 'Z', qubit: 4, position: { x: 4, y: 4 } },
    { type: 'CNOT', qubit: 3, targetQubit: 4, position: { x: 5, y: 3 } },
    { type: 'H', qubit: 5, position: { x: 6, y: 5 } },
    { type: 'X', qubit: 6, position: { x: 7, y: 6 } },
    { type: 'CNOT', qubit: 5, targetQubit: 6, position: { x: 8, y: 5 } },
    { type: 'RZ', qubit: 7, angle: Math.PI / 2, position: { x: 9, y: 7 } },
  ],
  currentState: '|ψ⟩ = α|0⟩ + β|1⟩',
};

export default function QuantumCircuit() {
  const { appState } = useWebSocket();
  const [circuit, setCircuit] = useState(mockCircuit);
  const [isAnimating, setIsAnimating] = useState(false);
  const [currentStep, setCurrentStep] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);

  useEffect(() => {
    if (isPlaying && isAnimating) {
      const interval = setInterval(() => {
        setCurrentStep((prev) => {
          if (prev >= circuit.gates.length - 1) {
            setIsPlaying(false);
            return 0;
          }
          return prev + 1;
        });
      }, 1000);
      return () => clearInterval(interval);
    }
  }, [isPlaying, isAnimating, circuit.gates.length]);

  const getGateColor = (type: string) => {
    switch (type) {
      case 'H': return 'from-purple-400 to-pink-500';
      case 'X': return 'from-red-400 to-pink-500';
      case 'Y': return 'from-yellow-400 to-orange-500';
      case 'Z': return 'from-blue-400 to-cyan-500';
      case 'CNOT': return 'from-green-400 to-emerald-500';
      case 'SWAP': return 'from-indigo-400 to-purple-500';
      case 'RX': return 'from-teal-400 to-cyan-500';
      case 'RY': return 'from-orange-400 to-red-500';
      case 'RZ': return 'from-pink-400 to-purple-500';
      default: return 'from-gray-400 to-gray-500';
    }
  };

  const getGateSymbol = (type: string) => {
    switch (type) {
      case 'H': return 'H';
      case 'X': return 'X';
      case 'Y': return 'Y';
      case 'Z': return 'Z';
      case 'CNOT': return '⊕';
      case 'SWAP': return '×';
      case 'RX': return 'Rx';
      case 'RY': return 'Ry';
      case 'RZ': return 'Rz';
      default: return '?';
    }
  };

  const handlePlay = () => {
    setIsPlaying(true);
    setIsAnimating(true);
  };

  const handlePause = () => {
    setIsPlaying(false);
  };

  const handleReset = () => {
    setCurrentStep(0);
    setIsPlaying(false);
    setIsAnimating(false);
  };

  const handleStepForward = () => {
    if (currentStep < circuit.gates.length - 1) {
      setCurrentStep(currentStep + 1);
    }
  };

  const handleStepBackward = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1);
    }
  };

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-purple-400 to-pink-500">
            <Cpu className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Quantum Circuit</h2>
        </div>
        <div className="flex items-center gap-2">
          <div className="text-sm text-gray-400">
            {circuit.qubits} qubits • {circuit.depth} depth
          </div>
        </div>
      </div>

      {/* Circuit Controls */}
      <div className="flex items-center justify-center gap-4 mb-6">
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleStepBackward}
          disabled={currentStep === 0}
          className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <ArrowRight className="w-4 h-4 rotate-180" />
        </motion.button>

        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={isPlaying ? handlePause : handlePlay}
          className="p-3 rounded-lg bg-gradient-to-r from-green-500 to-emerald-600 text-white hover:from-green-600 hover:to-emerald-700"
        >
          {isPlaying ? <Pause className="w-5 h-5" /> : <Play className="w-5 h-5" />}
        </motion.button>

        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleStepForward}
          disabled={currentStep === circuit.gates.length - 1}
          className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <ArrowRight className="w-4 h-4" />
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

      {/* Circuit Visualization */}
      <div className="relative bg-gray-800/30 rounded-lg p-6 overflow-x-auto">
        <div className="min-w-max">
          {/* Qubit Lines */}
          {Array.from({ length: circuit.qubits }, (_, i) => (
            <div key={i} className="flex items-center h-12 border-b border-gray-700">
              <div className="w-16 text-sm text-gray-400 text-right pr-4">q[{i}]</div>
              <div className="flex-1 relative">
                <div className="absolute inset-0 border-t border-gray-600"></div>
              </div>
            </div>
          ))}

          {/* Gates */}
          {circuit.gates.map((gate, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ 
                opacity: index <= currentStep ? 1 : 0.3,
                scale: index === currentStep ? 1.1 : 1,
              }}
              transition={{ delay: index * 0.1 }}
              className={`absolute ${
                index <= currentStep ? 'z-10' : 'z-0'
              }`}
              style={{
                left: `${gate.position.x * 80 + 80}px`,
                top: `${gate.position.y * 48 + 24}px`,
              }}
            >
              <div className={`p-2 rounded-lg bg-gradient-to-r ${getGateColor(gate.type)} text-white text-center min-w-[40px] text-sm font-bold shadow-lg`}>
                {getGateSymbol(gate.type)}
              </div>
              
              {/* Connection lines for CNOT and SWAP */}
              {gate.type === 'CNOT' && gate.targetQubit !== undefined && (
                <div 
                  className="absolute w-0.5 bg-green-400"
                  style={{
                    height: `${Math.abs(gate.qubit - gate.targetQubit) * 48}px`,
                    top: gate.qubit < gate.targetQubit ? '100%' : '0%',
                    left: '50%',
                    transform: 'translateX(-50%)',
                  }}
                />
              )}
              
              {gate.type === 'SWAP' && gate.targetQubit !== undefined && (
                <div 
                  className="absolute w-0.5 bg-purple-400"
                  style={{
                    height: `${Math.abs(gate.qubit - gate.targetQubit) * 48}px`,
                    top: gate.qubit < gate.targetQubit ? '100%' : '0%',
                    left: '50%',
                    transform: 'translateX(-50%)',
                  }}
                />
              )}
            </motion.div>
          ))}
        </div>
      </div>

      {/* Circuit State */}
      <div className="mt-6 p-4 bg-gray-800/30 rounded-lg">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-white font-medium mb-2">Current State</h3>
            <div className="text-sm text-gray-300 font-mono">
              {circuit.currentState}
            </div>
          </div>
          <div className="text-right">
            <div className="text-sm text-gray-400">Step {currentStep + 1} of {circuit.gates.length}</div>
            <div className="text-xs text-gray-500">
              {circuit.gates[currentStep]?.type || 'Initialization'}
            </div>
          </div>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="mt-4">
        <div className="flex justify-between text-sm text-gray-400 mb-2">
          <span>Circuit Progress</span>
          <span>{Math.round(((currentStep + 1) / circuit.gates.length) * 100)}%</span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-2">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${((currentStep + 1) / circuit.gates.length) * 100}%` }}
            transition={{ duration: 0.5 }}
            className="bg-gradient-to-r from-purple-500 to-pink-600 h-2 rounded-full"
          />
        </div>
      </div>

      {/* Quantum-inspired background effects */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-1/4 right-0 w-32 h-32 bg-gradient-to-r from-purple-500/5 to-pink-500/5 rounded-full blur-3xl"></div>
        <div className="absolute bottom-1/4 left-0 w-24 h-24 bg-gradient-to-r from-cyan-500/5 to-blue-500/5 rounded-full blur-2xl"></div>
      </div>
    </div>
  );
} 

import React, { useState, useEffect } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { Zap, Cpu, ArrowRight, Play, Pause, RotateCcw } from 'lucide-react';
import { motion } from 'framer-motion';

// Mock quantum circuit data
const mockCircuit = {
  qubits: 8,
  depth: 12,
  gates: [
    { type: 'H', qubit: 0, position: { x: 0, y: 0 } },
    { type: 'H', qubit: 1, position: { x: 0, y: 1 } },
    { type: 'CNOT', qubit: 0, targetQubit: 1, position: { x: 1, y: 0 } },
    { type: 'RX', qubit: 2, angle: Math.PI / 4, position: { x: 2, y: 2 } },
    { type: 'RY', qubit: 3, angle: Math.PI / 3, position: { x: 2, y: 3 } },
    { type: 'SWAP', qubit: 1, targetQubit: 2, position: { x: 3, y: 1 } },
    { type: 'Z', qubit: 4, position: { x: 4, y: 4 } },
    { type: 'CNOT', qubit: 3, targetQubit: 4, position: { x: 5, y: 3 } },
    { type: 'H', qubit: 5, position: { x: 6, y: 5 } },
    { type: 'X', qubit: 6, position: { x: 7, y: 6 } },
    { type: 'CNOT', qubit: 5, targetQubit: 6, position: { x: 8, y: 5 } },
    { type: 'RZ', qubit: 7, angle: Math.PI / 2, position: { x: 9, y: 7 } },
  ],
  currentState: '|ψ⟩ = α|0⟩ + β|1⟩',
};

export default function QuantumCircuit() {
  const { appState } = useWebSocket();
  const [circuit, setCircuit] = useState(mockCircuit);
  const [isAnimating, setIsAnimating] = useState(false);
  const [currentStep, setCurrentStep] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);

  useEffect(() => {
    if (isPlaying && isAnimating) {
      const interval = setInterval(() => {
        setCurrentStep((prev) => {
          if (prev >= circuit.gates.length - 1) {
            setIsPlaying(false);
            return 0;
          }
          return prev + 1;
        });
      }, 1000);
      return () => clearInterval(interval);
    }
  }, [isPlaying, isAnimating, circuit.gates.length]);

  const getGateColor = (type: string) => {
    switch (type) {
      case 'H': return 'from-purple-400 to-pink-500';
      case 'X': return 'from-red-400 to-pink-500';
      case 'Y': return 'from-yellow-400 to-orange-500';
      case 'Z': return 'from-blue-400 to-cyan-500';
      case 'CNOT': return 'from-green-400 to-emerald-500';
      case 'SWAP': return 'from-indigo-400 to-purple-500';
      case 'RX': return 'from-teal-400 to-cyan-500';
      case 'RY': return 'from-orange-400 to-red-500';
      case 'RZ': return 'from-pink-400 to-purple-500';
      default: return 'from-gray-400 to-gray-500';
    }
  };

  const getGateSymbol = (type: string) => {
    switch (type) {
      case 'H': return 'H';
      case 'X': return 'X';
      case 'Y': return 'Y';
      case 'Z': return 'Z';
      case 'CNOT': return '⊕';
      case 'SWAP': return '×';
      case 'RX': return 'Rx';
      case 'RY': return 'Ry';
      case 'RZ': return 'Rz';
      default: return '?';
    }
  };

  const handlePlay = () => {
    setIsPlaying(true);
    setIsAnimating(true);
  };

  const handlePause = () => {
    setIsPlaying(false);
  };

  const handleReset = () => {
    setCurrentStep(0);
    setIsPlaying(false);
    setIsAnimating(false);
  };

  const handleStepForward = () => {
    if (currentStep < circuit.gates.length - 1) {
      setCurrentStep(currentStep + 1);
    }
  };

  const handleStepBackward = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1);
    }
  };

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-purple-400 to-pink-500">
            <Cpu className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Quantum Circuit</h2>
        </div>
        <div className="flex items-center gap-2">
          <div className="text-sm text-gray-400">
            {circuit.qubits} qubits • {circuit.depth} depth
          </div>
        </div>
      </div>

      {/* Circuit Controls */}
      <div className="flex items-center justify-center gap-4 mb-6">
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleStepBackward}
          disabled={currentStep === 0}
          className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <ArrowRight className="w-4 h-4 rotate-180" />
        </motion.button>

        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={isPlaying ? handlePause : handlePlay}
          className="p-3 rounded-lg bg-gradient-to-r from-green-500 to-emerald-600 text-white hover:from-green-600 hover:to-emerald-700"
        >
          {isPlaying ? <Pause className="w-5 h-5" /> : <Play className="w-5 h-5" />}
        </motion.button>

        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleStepForward}
          disabled={currentStep === circuit.gates.length - 1}
          className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <ArrowRight className="w-4 h-4" />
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

      {/* Circuit Visualization */}
      <div className="relative bg-gray-800/30 rounded-lg p-6 overflow-x-auto">
        <div className="min-w-max">
          {/* Qubit Lines */}
          {Array.from({ length: circuit.qubits }, (_, i) => (
            <div key={i} className="flex items-center h-12 border-b border-gray-700">
              <div className="w-16 text-sm text-gray-400 text-right pr-4">q[{i}]</div>
              <div className="flex-1 relative">
                <div className="absolute inset-0 border-t border-gray-600"></div>
              </div>
            </div>
          ))}

          {/* Gates */}
          {circuit.gates.map((gate, index) => (
            <motion.div
              key={index}
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ 
                opacity: index <= currentStep ? 1 : 0.3,
                scale: index === currentStep ? 1.1 : 1,
              }}
              transition={{ delay: index * 0.1 }}
              className={`absolute ${
                index <= currentStep ? 'z-10' : 'z-0'
              }`}
              style={{
                left: `${gate.position.x * 80 + 80}px`,
                top: `${gate.position.y * 48 + 24}px`,
              }}
            >
              <div className={`p-2 rounded-lg bg-gradient-to-r ${getGateColor(gate.type)} text-white text-center min-w-[40px] text-sm font-bold shadow-lg`}>
                {getGateSymbol(gate.type)}
              </div>
              
              {/* Connection lines for CNOT and SWAP */}
              {gate.type === 'CNOT' && gate.targetQubit !== undefined && (
                <div 
                  className="absolute w-0.5 bg-green-400"
                  style={{
                    height: `${Math.abs(gate.qubit - gate.targetQubit) * 48}px`,
                    top: gate.qubit < gate.targetQubit ? '100%' : '0%',
                    left: '50%',
                    transform: 'translateX(-50%)',
                  }}
                />
              )}
              
              {gate.type === 'SWAP' && gate.targetQubit !== undefined && (
                <div 
                  className="absolute w-0.5 bg-purple-400"
                  style={{
                    height: `${Math.abs(gate.qubit - gate.targetQubit) * 48}px`,
                    top: gate.qubit < gate.targetQubit ? '100%' : '0%',
                    left: '50%',
                    transform: 'translateX(-50%)',
                  }}
                />
              )}
            </motion.div>
          ))}
        </div>
      </div>

      {/* Circuit State */}
      <div className="mt-6 p-4 bg-gray-800/30 rounded-lg">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-white font-medium mb-2">Current State</h3>
            <div className="text-sm text-gray-300 font-mono">
              {circuit.currentState}
            </div>
          </div>
          <div className="text-right">
            <div className="text-sm text-gray-400">Step {currentStep + 1} of {circuit.gates.length}</div>
            <div className="text-xs text-gray-500">
              {circuit.gates[currentStep]?.type || 'Initialization'}
            </div>
          </div>
        </div>
      </div>

      {/* Progress Bar */}
      <div className="mt-4">
        <div className="flex justify-between text-sm text-gray-400 mb-2">
          <span>Circuit Progress</span>
          <span>{Math.round(((currentStep + 1) / circuit.gates.length) * 100)}%</span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-2">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${((currentStep + 1) / circuit.gates.length) * 100}%` }}
            transition={{ duration: 0.5 }}
            className="bg-gradient-to-r from-purple-500 to-pink-600 h-2 rounded-full"
          />
        </div>
      </div>

      {/* Quantum-inspired background effects */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-1/4 right-0 w-32 h-32 bg-gradient-to-r from-purple-500/5 to-pink-500/5 rounded-full blur-3xl"></div>
        <div className="absolute bottom-1/4 left-0 w-24 h-24 bg-gradient-to-r from-cyan-500/5 to-blue-500/5 rounded-full blur-2xl"></div>
      </div>
    </div>
  );
} 