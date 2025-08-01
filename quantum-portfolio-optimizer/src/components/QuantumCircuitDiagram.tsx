'use client';

import React, { useState, useEffect, useRef } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { Play, Pause, RotateCcw, SkipForward, SkipBack, Download, Settings } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import * as d3 from 'd3';

interface QuantumGate {
  id: string;
  type: 'H' | 'X' | 'Y' | 'Z' | 'CNOT' | 'SWAP' | 'RX' | 'RY' | 'RZ' | 'MEASURE';
  qubit: number;
  targetQubit?: number;
  angle?: number;
  position: { x: number; y: number };
  isActive: boolean;
  isExecuted: boolean;
  executionTime: number;
}

interface QuantumState {
  qubit: number;
  state: string;
  amplitude: number;
  phase: number;
}

export default function QuantumCircuitDiagram() {
  const { appState } = useWebSocket();
  const svgRef = useRef<SVGSVGElement>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentStep, setCurrentStep] = useState(0);
  const [executionSpeed, setExecutionSpeed] = useState(1000);
  const [showStates, setShowStates] = useState(true);
  const [showAmplitudes, setShowAmplitudes] = useState(true);

  // Enhanced quantum circuit with more gates and states
  const [circuit, setCircuit] = useState<QuantumGate[]>([
    { id: 'h1', type: 'H', qubit: 0, position: { x: 1, y: 0 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'h2', type: 'H', qubit: 1, position: { x: 1, y: 1 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'cnot1', type: 'CNOT', qubit: 0, targetQubit: 1, position: { x: 2, y: 0 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'rx1', type: 'RX', qubit: 2, angle: Math.PI / 4, position: { x: 3, y: 2 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'ry1', type: 'RY', qubit: 3, angle: Math.PI / 3, position: { x: 3, y: 3 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'swap1', type: 'SWAP', qubit: 1, targetQubit: 2, position: { x: 4, y: 1 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'z1', type: 'Z', qubit: 4, position: { x: 5, y: 4 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'cnot2', type: 'CNOT', qubit: 3, targetQubit: 4, position: { x: 6, y: 3 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'h3', type: 'H', qubit: 5, position: { x: 7, y: 5 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'x1', type: 'X', qubit: 6, position: { x: 8, y: 6 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'cnot3', type: 'CNOT', qubit: 5, targetQubit: 6, position: { x: 9, y: 5 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'rz1', type: 'RZ', qubit: 7, angle: Math.PI / 2, position: { x: 10, y: 7 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'measure1', type: 'MEASURE', qubit: 0, position: { x: 11, y: 0 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'measure2', type: 'MEASURE', qubit: 1, position: { x: 11, y: 1 }, isActive: false, isExecuted: false, executionTime: 0 },
  ]);

  const [quantumStates, setQuantumStates] = useState<QuantumState[]>([
    { qubit: 0, state: '|0⟩', amplitude: 1, phase: 0 },
    { qubit: 1, state: '|0⟩', amplitude: 1, phase: 0 },
    { qubit: 2, state: '|0⟩', amplitude: 1, phase: 0 },
    { qubit: 3, state: '|0⟩', amplitude: 1, phase: 0 },
    { qubit: 4, state: '|0⟩', amplitude: 1, phase: 0 },
    { qubit: 5, state: '|0⟩', amplitude: 1, phase: 0 },
    { qubit: 6, state: '|0⟩', amplitude: 1, phase: 0 },
    { qubit: 7, state: '|0⟩', amplitude: 1, phase: 0 },
  ]);

  const numQubits = 8;
  const circuitWidth = 12;

  useEffect(() => {
    if (isPlaying) {
      const interval = setInterval(() => {
        setCurrentStep((prev) => {
          if (prev >= circuit.length - 1) {
            setIsPlaying(false);
            return 0;
          }
          return prev + 1;
        });
      }, executionSpeed);
      return () => clearInterval(interval);
    }
  }, [isPlaying, executionSpeed, circuit.length]);

  useEffect(() => {
    // Update circuit execution state
    setCircuit(prev => prev.map((gate, index) => ({
      ...gate,
      isActive: index === currentStep,
      isExecuted: index < currentStep,
      executionTime: index < currentStep ? Date.now() : 0,
    })));

    // Update quantum states based on executed gates
    updateQuantumStates();
  }, [currentStep]);

  const updateQuantumStates = () => {
    setQuantumStates(prev => {
      const newStates = [...prev];
      
      // Simulate quantum state evolution based on executed gates
      circuit.slice(0, currentStep + 1).forEach(gate => {
        if (gate.isExecuted || gate.isActive) {
          switch (gate.type) {
            case 'H':
              newStates[gate.qubit] = {
                ...newStates[gate.qubit],
                state: '|+⟩',
                amplitude: 1 / Math.sqrt(2),
                phase: 0,
              };
              break;
            case 'X':
              newStates[gate.qubit] = {
                ...newStates[gate.qubit],
                state: '|1⟩',
                amplitude: 1,
                phase: Math.PI,
              };
              break;
            case 'CNOT':
              if (gate.targetQubit !== undefined) {
                // Simulate entanglement
                newStates[gate.qubit] = {
                  ...newStates[gate.qubit],
                  state: '|ψ⟩',
                  amplitude: 0.707,
                  phase: Math.PI / 4,
                };
                newStates[gate.targetQubit] = {
                  ...newStates[gate.targetQubit],
                  state: '|ψ⟩',
                  amplitude: 0.707,
                  phase: Math.PI / 4,
                };
              }
              break;
            case 'MEASURE':
              newStates[gate.qubit] = {
                ...newStates[gate.qubit],
                state: Math.random() > 0.5 ? '|1⟩' : '|0⟩',
                amplitude: 1,
                phase: 0,
              };
              break;
          }
        }
      });
      
      return newStates;
    });
  };

  const getGateColor = (type: string, isActive: boolean, isExecuted: boolean) => {
    if (isActive) return 'from-yellow-400 to-orange-500';
    if (isExecuted) return 'from-green-400 to-emerald-500';
    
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
      case 'MEASURE': return 'from-gray-400 to-gray-500';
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
      case 'MEASURE': return 'M';
      default: return '?';
    }
  };

  const handlePlay = () => setIsPlaying(true);
  const handlePause = () => setIsPlaying(false);
  const handleReset = () => {
    setCurrentStep(0);
    setIsPlaying(false);
  };
  const handleStepForward = () => {
    if (currentStep < circuit.length - 1) {
      setCurrentStep(currentStep + 1);
    }
  };
  const handleStepBackward = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1);
    }
  };

  const exportCircuit = () => {
    const svg = svgRef.current;
    if (svg) {
      const svgData = new XMLSerializer().serializeToString(svg);
      const svgBlob = new Blob([svgData], { type: 'image/svg+xml;charset=utf-8' });
      const svgUrl = URL.createObjectURL(svgBlob);
      const downloadLink = document.createElement('a');
      downloadLink.href = svgUrl;
      downloadLink.download = 'quantum-circuit.svg';
      document.body.appendChild(downloadLink);
      downloadLink.click();
      document.body.removeChild(downloadLink);
    }
  };

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-purple-400 to-pink-500">
            <Settings className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Advanced Quantum Circuit</h2>
        </div>
        <div className="flex items-center gap-2">
          <div className="text-sm text-gray-400">
            {circuit.length} gates • {numQubits} qubits
          </div>
        </div>
      </div>

      {/* Enhanced Controls */}
      <div className="flex items-center justify-center gap-4 mb-6">
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleStepBackward}
          disabled={currentStep === 0}
          className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <SkipBack className="w-4 h-4" />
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
          disabled={currentStep === circuit.length - 1}
          className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <SkipForward className="w-4 h-4" />
        </motion.button>

        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleReset}
          className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50"
        >
          <RotateCcw className="w-4 h-4" />
        </motion.button>

        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={exportCircuit}
          className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50"
        >
          <Download className="w-4 h-4" />
        </motion.button>
      </div>

      {/* Speed Control */}
      <div className="flex items-center gap-4 mb-4">
        <label className="text-sm text-gray-400">Speed:</label>
        <input
          type="range"
          min="200"
          max="2000"
          step="100"
          value={executionSpeed}
          onChange={(e) => setExecutionSpeed(parseInt(e.target.value))}
          className="w-32"
        />
        <span className="text-sm text-gray-400">{executionSpeed}ms</span>
      </div>

      {/* Circuit Visualization */}
      <div className="relative bg-gray-800/30 rounded-lg p-6 overflow-x-auto">
        <svg
          ref={svgRef}
          width={circuitWidth * 100}
          height={numQubits * 80}
          className="w-full"
        >
          {/* Qubit Lines */}
          {Array.from({ length: numQubits }, (_, i) => (
            <g key={`qubit-${i}`}>
              <line
                x1="50"
                y1={i * 80 + 40}
                x2={circuitWidth * 100 - 50}
                y2={i * 80 + 40}
                stroke="#374151"
                strokeWidth="2"
                strokeDasharray="5,5"
              />
              <text
                x="20"
                y={i * 80 + 45}
                fill="#9ca3af"
                fontSize="12"
                textAnchor="end"
              >
                q[{i}]
              </text>
            </g>
          ))}

          {/* Gates */}
          {circuit.map((gate, index) => (
            <g key={gate.id}>
              <motion.rect
                initial={{ scale: 0, opacity: 0 }}
                animate={{
                  scale: gate.isActive ? 1.2 : 1,
                  opacity: gate.isExecuted ? 0.8 : gate.isActive ? 1 : 0.6,
                }}
                transition={{ duration: 0.3 }}
                x={gate.position.x * 80 + 20}
                y={gate.position.y * 80 + 20}
                width="40"
                height="40"
                rx="8"
                className={`fill-current ${getGateColor(gate.type, gate.isActive, gate.isExecuted)}`}
                opacity={gate.isExecuted ? 0.8 : gate.isActive ? 1 : 0.6}
              />
              <text
                x={gate.position.x * 80 + 40}
                y={gate.position.y * 80 + 45}
                fill="white"
                fontSize="14"
                fontWeight="bold"
                textAnchor="middle"
                dominantBaseline="middle"
              >
                {getGateSymbol(gate.type)}
              </text>

              {/* Connection lines for CNOT and SWAP */}
              {gate.type === 'CNOT' && gate.targetQubit !== undefined && (
                <motion.line
                  initial={{ pathLength: 0 }}
                  animate={{ pathLength: gate.isExecuted ? 1 : 0 }}
                  transition={{ duration: 0.5 }}
                  x1={gate.position.x * 80 + 40}
                  y1={gate.position.y * 80 + 40}
                  x2={gate.position.x * 80 + 40}
                  y2={gate.targetQubit * 80 + 40}
                  stroke="#10b981"
                  strokeWidth="3"
                  strokeDasharray="5,5"
                />
              )}

              {gate.type === 'SWAP' && gate.targetQubit !== undefined && (
                <motion.line
                  initial={{ pathLength: 0 }}
                  animate={{ pathLength: gate.isExecuted ? 1 : 0 }}
                  transition={{ duration: 0.5 }}
                  x1={gate.position.x * 80 + 40}
                  y1={gate.position.y * 80 + 40}
                  x2={gate.position.x * 80 + 40}
                  y2={gate.targetQubit * 80 + 40}
                  stroke="#8b5cf6"
                  strokeWidth="3"
                  strokeDasharray="5,5"
                />
              )}
            </g>
          ))}
        </svg>
      </div>

      {/* Quantum States Display */}
      {showStates && (
        <div className="mt-6 p-4 bg-gray-800/30 rounded-lg">
          <h3 className="text-white font-medium mb-4">Quantum States</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {quantumStates.map((state, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className="bg-gray-700/50 rounded-lg p-3"
              >
                <div className="text-sm text-gray-400">Qubit {index}</div>
                <div className="text-lg font-mono text-white">{state.state}</div>
                {showAmplitudes && (
                  <div className="text-xs text-gray-400">
                    |α| = {state.amplitude.toFixed(3)}
                  </div>
                )}
              </motion.div>
            ))}
          </div>
        </div>
      )}

      {/* Circuit Progress */}
      <div className="mt-6">
        <div className="flex justify-between text-sm text-gray-400 mb-2">
          <span>Circuit Progress</span>
          <span>{Math.round(((currentStep + 1) / circuit.length) * 100)}%</span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-3">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${((currentStep + 1) / circuit.length) * 100}%` }}
            transition={{ duration: 0.5 }}
            className="bg-gradient-to-r from-purple-500 to-pink-600 h-3 rounded-full"
          />
        </div>
      </div>

      {/* Current Gate Info */}
      <div className="mt-4 p-4 bg-gray-800/30 rounded-lg">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-white font-medium mb-1">Current Gate</h3>
            <p className="text-sm text-gray-300">
              {circuit[currentStep]?.type || 'Initialization'} on Qubit {circuit[currentStep]?.qubit}
            </p>
          </div>
          <div className="text-right">
            <div className="text-sm text-gray-400">
              Step {currentStep + 1} of {circuit.length}
            </div>
            <div className="text-xs text-gray-500">
              {circuit[currentStep]?.isActive ? 'Executing...' : 'Ready'}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
} 

import React, { useState, useEffect, useRef } from 'react';
import { useWebSocket } from '@/context/WebSocketContext';
import { Play, Pause, RotateCcw, SkipForward, SkipBack, Download, Settings } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import * as d3 from 'd3';

interface QuantumGate {
  id: string;
  type: 'H' | 'X' | 'Y' | 'Z' | 'CNOT' | 'SWAP' | 'RX' | 'RY' | 'RZ' | 'MEASURE';
  qubit: number;
  targetQubit?: number;
  angle?: number;
  position: { x: number; y: number };
  isActive: boolean;
  isExecuted: boolean;
  executionTime: number;
}

interface QuantumState {
  qubit: number;
  state: string;
  amplitude: number;
  phase: number;
}

export default function QuantumCircuitDiagram() {
  const { appState } = useWebSocket();
  const svgRef = useRef<SVGSVGElement>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentStep, setCurrentStep] = useState(0);
  const [executionSpeed, setExecutionSpeed] = useState(1000);
  const [showStates, setShowStates] = useState(true);
  const [showAmplitudes, setShowAmplitudes] = useState(true);

  // Enhanced quantum circuit with more gates and states
  const [circuit, setCircuit] = useState<QuantumGate[]>([
    { id: 'h1', type: 'H', qubit: 0, position: { x: 1, y: 0 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'h2', type: 'H', qubit: 1, position: { x: 1, y: 1 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'cnot1', type: 'CNOT', qubit: 0, targetQubit: 1, position: { x: 2, y: 0 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'rx1', type: 'RX', qubit: 2, angle: Math.PI / 4, position: { x: 3, y: 2 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'ry1', type: 'RY', qubit: 3, angle: Math.PI / 3, position: { x: 3, y: 3 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'swap1', type: 'SWAP', qubit: 1, targetQubit: 2, position: { x: 4, y: 1 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'z1', type: 'Z', qubit: 4, position: { x: 5, y: 4 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'cnot2', type: 'CNOT', qubit: 3, targetQubit: 4, position: { x: 6, y: 3 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'h3', type: 'H', qubit: 5, position: { x: 7, y: 5 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'x1', type: 'X', qubit: 6, position: { x: 8, y: 6 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'cnot3', type: 'CNOT', qubit: 5, targetQubit: 6, position: { x: 9, y: 5 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'rz1', type: 'RZ', qubit: 7, angle: Math.PI / 2, position: { x: 10, y: 7 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'measure1', type: 'MEASURE', qubit: 0, position: { x: 11, y: 0 }, isActive: false, isExecuted: false, executionTime: 0 },
    { id: 'measure2', type: 'MEASURE', qubit: 1, position: { x: 11, y: 1 }, isActive: false, isExecuted: false, executionTime: 0 },
  ]);

  const [quantumStates, setQuantumStates] = useState<QuantumState[]>([
    { qubit: 0, state: '|0⟩', amplitude: 1, phase: 0 },
    { qubit: 1, state: '|0⟩', amplitude: 1, phase: 0 },
    { qubit: 2, state: '|0⟩', amplitude: 1, phase: 0 },
    { qubit: 3, state: '|0⟩', amplitude: 1, phase: 0 },
    { qubit: 4, state: '|0⟩', amplitude: 1, phase: 0 },
    { qubit: 5, state: '|0⟩', amplitude: 1, phase: 0 },
    { qubit: 6, state: '|0⟩', amplitude: 1, phase: 0 },
    { qubit: 7, state: '|0⟩', amplitude: 1, phase: 0 },
  ]);

  const numQubits = 8;
  const circuitWidth = 12;

  useEffect(() => {
    if (isPlaying) {
      const interval = setInterval(() => {
        setCurrentStep((prev) => {
          if (prev >= circuit.length - 1) {
            setIsPlaying(false);
            return 0;
          }
          return prev + 1;
        });
      }, executionSpeed);
      return () => clearInterval(interval);
    }
  }, [isPlaying, executionSpeed, circuit.length]);

  useEffect(() => {
    // Update circuit execution state
    setCircuit(prev => prev.map((gate, index) => ({
      ...gate,
      isActive: index === currentStep,
      isExecuted: index < currentStep,
      executionTime: index < currentStep ? Date.now() : 0,
    })));

    // Update quantum states based on executed gates
    updateQuantumStates();
  }, [currentStep]);

  const updateQuantumStates = () => {
    setQuantumStates(prev => {
      const newStates = [...prev];
      
      // Simulate quantum state evolution based on executed gates
      circuit.slice(0, currentStep + 1).forEach(gate => {
        if (gate.isExecuted || gate.isActive) {
          switch (gate.type) {
            case 'H':
              newStates[gate.qubit] = {
                ...newStates[gate.qubit],
                state: '|+⟩',
                amplitude: 1 / Math.sqrt(2),
                phase: 0,
              };
              break;
            case 'X':
              newStates[gate.qubit] = {
                ...newStates[gate.qubit],
                state: '|1⟩',
                amplitude: 1,
                phase: Math.PI,
              };
              break;
            case 'CNOT':
              if (gate.targetQubit !== undefined) {
                // Simulate entanglement
                newStates[gate.qubit] = {
                  ...newStates[gate.qubit],
                  state: '|ψ⟩',
                  amplitude: 0.707,
                  phase: Math.PI / 4,
                };
                newStates[gate.targetQubit] = {
                  ...newStates[gate.targetQubit],
                  state: '|ψ⟩',
                  amplitude: 0.707,
                  phase: Math.PI / 4,
                };
              }
              break;
            case 'MEASURE':
              newStates[gate.qubit] = {
                ...newStates[gate.qubit],
                state: Math.random() > 0.5 ? '|1⟩' : '|0⟩',
                amplitude: 1,
                phase: 0,
              };
              break;
          }
        }
      });
      
      return newStates;
    });
  };

  const getGateColor = (type: string, isActive: boolean, isExecuted: boolean) => {
    if (isActive) return 'from-yellow-400 to-orange-500';
    if (isExecuted) return 'from-green-400 to-emerald-500';
    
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
      case 'MEASURE': return 'from-gray-400 to-gray-500';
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
      case 'MEASURE': return 'M';
      default: return '?';
    }
  };

  const handlePlay = () => setIsPlaying(true);
  const handlePause = () => setIsPlaying(false);
  const handleReset = () => {
    setCurrentStep(0);
    setIsPlaying(false);
  };
  const handleStepForward = () => {
    if (currentStep < circuit.length - 1) {
      setCurrentStep(currentStep + 1);
    }
  };
  const handleStepBackward = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1);
    }
  };

  const exportCircuit = () => {
    const svg = svgRef.current;
    if (svg) {
      const svgData = new XMLSerializer().serializeToString(svg);
      const svgBlob = new Blob([svgData], { type: 'image/svg+xml;charset=utf-8' });
      const svgUrl = URL.createObjectURL(svgBlob);
      const downloadLink = document.createElement('a');
      downloadLink.href = svgUrl;
      downloadLink.download = 'quantum-circuit.svg';
      document.body.appendChild(downloadLink);
      downloadLink.click();
      document.body.removeChild(downloadLink);
    }
  };

  return (
    <div className="bg-gray-900/50 backdrop-blur-sm border border-gray-800 rounded-xl p-6">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-r from-purple-400 to-pink-500">
            <Settings className="w-5 h-5 text-white" />
          </div>
          <h2 className="text-xl font-semibold text-white">Advanced Quantum Circuit</h2>
        </div>
        <div className="flex items-center gap-2">
          <div className="text-sm text-gray-400">
            {circuit.length} gates • {numQubits} qubits
          </div>
        </div>
      </div>

      {/* Enhanced Controls */}
      <div className="flex items-center justify-center gap-4 mb-6">
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleStepBackward}
          disabled={currentStep === 0}
          className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <SkipBack className="w-4 h-4" />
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
          disabled={currentStep === circuit.length - 1}
          className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <SkipForward className="w-4 h-4" />
        </motion.button>

        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleReset}
          className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50"
        >
          <RotateCcw className="w-4 h-4" />
        </motion.button>

        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={exportCircuit}
          className="p-2 rounded-lg bg-gray-800/50 text-gray-300 hover:bg-gray-700/50"
        >
          <Download className="w-4 h-4" />
        </motion.button>
      </div>

      {/* Speed Control */}
      <div className="flex items-center gap-4 mb-4">
        <label className="text-sm text-gray-400">Speed:</label>
        <input
          type="range"
          min="200"
          max="2000"
          step="100"
          value={executionSpeed}
          onChange={(e) => setExecutionSpeed(parseInt(e.target.value))}
          className="w-32"
        />
        <span className="text-sm text-gray-400">{executionSpeed}ms</span>
      </div>

      {/* Circuit Visualization */}
      <div className="relative bg-gray-800/30 rounded-lg p-6 overflow-x-auto">
        <svg
          ref={svgRef}
          width={circuitWidth * 100}
          height={numQubits * 80}
          className="w-full"
        >
          {/* Qubit Lines */}
          {Array.from({ length: numQubits }, (_, i) => (
            <g key={`qubit-${i}`}>
              <line
                x1="50"
                y1={i * 80 + 40}
                x2={circuitWidth * 100 - 50}
                y2={i * 80 + 40}
                stroke="#374151"
                strokeWidth="2"
                strokeDasharray="5,5"
              />
              <text
                x="20"
                y={i * 80 + 45}
                fill="#9ca3af"
                fontSize="12"
                textAnchor="end"
              >
                q[{i}]
              </text>
            </g>
          ))}

          {/* Gates */}
          {circuit.map((gate, index) => (
            <g key={gate.id}>
              <motion.rect
                initial={{ scale: 0, opacity: 0 }}
                animate={{
                  scale: gate.isActive ? 1.2 : 1,
                  opacity: gate.isExecuted ? 0.8 : gate.isActive ? 1 : 0.6,
                }}
                transition={{ duration: 0.3 }}
                x={gate.position.x * 80 + 20}
                y={gate.position.y * 80 + 20}
                width="40"
                height="40"
                rx="8"
                className={`fill-current ${getGateColor(gate.type, gate.isActive, gate.isExecuted)}`}
                opacity={gate.isExecuted ? 0.8 : gate.isActive ? 1 : 0.6}
              />
              <text
                x={gate.position.x * 80 + 40}
                y={gate.position.y * 80 + 45}
                fill="white"
                fontSize="14"
                fontWeight="bold"
                textAnchor="middle"
                dominantBaseline="middle"
              >
                {getGateSymbol(gate.type)}
              </text>

              {/* Connection lines for CNOT and SWAP */}
              {gate.type === 'CNOT' && gate.targetQubit !== undefined && (
                <motion.line
                  initial={{ pathLength: 0 }}
                  animate={{ pathLength: gate.isExecuted ? 1 : 0 }}
                  transition={{ duration: 0.5 }}
                  x1={gate.position.x * 80 + 40}
                  y1={gate.position.y * 80 + 40}
                  x2={gate.position.x * 80 + 40}
                  y2={gate.targetQubit * 80 + 40}
                  stroke="#10b981"
                  strokeWidth="3"
                  strokeDasharray="5,5"
                />
              )}

              {gate.type === 'SWAP' && gate.targetQubit !== undefined && (
                <motion.line
                  initial={{ pathLength: 0 }}
                  animate={{ pathLength: gate.isExecuted ? 1 : 0 }}
                  transition={{ duration: 0.5 }}
                  x1={gate.position.x * 80 + 40}
                  y1={gate.position.y * 80 + 40}
                  x2={gate.position.x * 80 + 40}
                  y2={gate.targetQubit * 80 + 40}
                  stroke="#8b5cf6"
                  strokeWidth="3"
                  strokeDasharray="5,5"
                />
              )}
            </g>
          ))}
        </svg>
      </div>

      {/* Quantum States Display */}
      {showStates && (
        <div className="mt-6 p-4 bg-gray-800/30 rounded-lg">
          <h3 className="text-white font-medium mb-4">Quantum States</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {quantumStates.map((state, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.1 }}
                className="bg-gray-700/50 rounded-lg p-3"
              >
                <div className="text-sm text-gray-400">Qubit {index}</div>
                <div className="text-lg font-mono text-white">{state.state}</div>
                {showAmplitudes && (
                  <div className="text-xs text-gray-400">
                    |α| = {state.amplitude.toFixed(3)}
                  </div>
                )}
              </motion.div>
            ))}
          </div>
        </div>
      )}

      {/* Circuit Progress */}
      <div className="mt-6">
        <div className="flex justify-between text-sm text-gray-400 mb-2">
          <span>Circuit Progress</span>
          <span>{Math.round(((currentStep + 1) / circuit.length) * 100)}%</span>
        </div>
        <div className="w-full bg-gray-700 rounded-full h-3">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${((currentStep + 1) / circuit.length) * 100}%` }}
            transition={{ duration: 0.5 }}
            className="bg-gradient-to-r from-purple-500 to-pink-600 h-3 rounded-full"
          />
        </div>
      </div>

      {/* Current Gate Info */}
      <div className="mt-4 p-4 bg-gray-800/30 rounded-lg">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-white font-medium mb-1">Current Gate</h3>
            <p className="text-sm text-gray-300">
              {circuit[currentStep]?.type || 'Initialization'} on Qubit {circuit[currentStep]?.qubit}
            </p>
          </div>
          <div className="text-right">
            <div className="text-sm text-gray-400">
              Step {currentStep + 1} of {circuit.length}
            </div>
            <div className="text-xs text-gray-500">
              {circuit[currentStep]?.isActive ? 'Executing...' : 'Ready'}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
} 