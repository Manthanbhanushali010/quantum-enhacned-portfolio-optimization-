export interface QuantumStatus {
  qubits: number;
  coherence: number;
  gateFidelity: number;
  temperature: number;
  errorRate: number;
  isConnected: boolean;
  lastUpdate: Date;
}

export interface PortfolioAsset {
  symbol: string;
  name: string;
  allocation: number;
  price: number;
  change24h: number;
  quantumScore: number;
  sharpeRatio: number;
  volatility: number;
  esgScore: number;
}

export interface OptimizationControls {
  riskTolerance: number; // 0-100
  targetReturn: number; // percentage
  esgWeight: number; // 0-100
  maxDrawdown: number; // percentage
  timeHorizon: number; // months
  rebalanceFrequency: number; // days
}

export interface OptimizationProgress {
  step: number;
  totalSteps: number;
  currentStep: string;
  progress: number; // 0-100
  estimatedTimeRemaining: number; // seconds
  status: 'idle' | 'running' | 'completed' | 'error';
  error?: string;
}

export interface QuantumCircuit {
  gates: QuantumGate[];
  qubits: number;
  depth: number;
  currentState: string;
}

export interface QuantumGate {
  type: 'H' | 'X' | 'Y' | 'Z' | 'CNOT' | 'SWAP' | 'RX' | 'RY' | 'RZ';
  qubit: number;
  targetQubit?: number;
  angle?: number;
  position: { x: number; y: number };
}

export interface PortfolioMetrics {
  totalValue: number;
  totalReturn: number;
  sharpeRatio: number;
  maxDrawdown: number;
  volatility: number;
  beta: number;
  alpha: number;
  informationRatio: number;
  quantumEnhancement: number;
}

export interface WebSocketMessage {
  type: 'quantum_status' | 'portfolio_update' | 'optimization_progress' | 'circuit_update' | 'metrics_update';
  data: QuantumStatus | PortfolioAsset[] | OptimizationProgress | QuantumCircuit | PortfolioMetrics;
  timestamp: Date;
}

export interface AppState {
  quantumStatus: QuantumStatus;
  portfolio: PortfolioAsset[];
  controls: OptimizationControls;
  progress: OptimizationProgress;
  circuit: QuantumCircuit;
  metrics: PortfolioMetrics;
  isConnected: boolean;
} 