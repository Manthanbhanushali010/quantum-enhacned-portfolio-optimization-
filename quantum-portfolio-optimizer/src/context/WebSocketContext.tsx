'use client';

import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { WebSocketMessage, AppState } from '@/types';

interface WebSocketContextType {
  isConnected: boolean;
  sendMessage: (message: WebSocketMessage) => void;
  appState: AppState;
}

const WebSocketContext = createContext<WebSocketContextType | undefined>(undefined);

const initialAppState: AppState = {
  quantumStatus: {
    qubits: 0,
    coherence: 0,
    gateFidelity: 0,
    temperature: 0,
    errorRate: 0,
    isConnected: false,
    lastUpdate: new Date(),
  },
  portfolio: [],
  controls: {
    riskTolerance: 50,
    targetReturn: 8,
    esgWeight: 30,
    maxDrawdown: 15,
    timeHorizon: 12,
    rebalanceFrequency: 30,
  },
  progress: {
    step: 0,
    totalSteps: 0,
    currentStep: '',
    progress: 0,
    estimatedTimeRemaining: 0,
    status: 'idle',
  },
  circuit: {
    gates: [],
    qubits: 0,
    depth: 0,
    currentState: '',
  },
  metrics: {
    totalValue: 0,
    totalReturn: 0,
    sharpeRatio: 0,
    maxDrawdown: 0,
    volatility: 0,
    beta: 0,
    alpha: 0,
    informationRatio: 0,
    quantumEnhancement: 0,
  },
  isConnected: false,
};

export function WebSocketProvider({ children }: { children: ReactNode }) {
  const [socket, setSocket] = useState<WebSocket | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [appState, setAppState] = useState<AppState>(initialAppState);

  useEffect(() => {
    // In a real application, this would connect to your WebSocket server
    // For demo purposes, we'll simulate WebSocket behavior
    const mockSocket = {
      send: (data: string) => {
        console.log('Mock WebSocket send:', data);
      },
      close: () => {
        console.log('Mock WebSocket closed');
      },
    } as WebSocket;

    setSocket(mockSocket);
    setIsConnected(true);

    // Simulate real-time updates
    const interval = setInterval(() => {
      setAppState(prev => ({
        ...prev,
        quantumStatus: {
          ...prev.quantumStatus,
          qubits: Math.floor(Math.random() * 50) + 20,
          coherence: Math.random() * 100,
          gateFidelity: 95 + Math.random() * 5,
          temperature: Math.random() * 0.1,
          errorRate: Math.random() * 0.01,
          lastUpdate: new Date(),
        },
        metrics: {
          ...prev.metrics,
          totalValue: 1000000 + Math.random() * 50000,
          totalReturn: 5 + Math.random() * 10,
          sharpeRatio: 1.2 + Math.random() * 0.8,
          quantumEnhancement: 15 + Math.random() * 10,
        },
      }));
    }, 2000);

    return () => {
      clearInterval(interval);
      mockSocket.close();
    };
  }, []);

  const sendMessage = (message: WebSocketMessage) => {
    if (socket && isConnected) {
      socket.send(JSON.stringify(message));
    }
  };

  return (
    <WebSocketContext.Provider value={{ isConnected, sendMessage, appState }}>
      {children}
    </WebSocketContext.Provider>
  );
}

export function useWebSocket() {
  const context = useContext(WebSocketContext);
  if (context === undefined) {
    throw new Error('useWebSocket must be used within a WebSocketProvider');
  }
  return context;
} 

import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { WebSocketMessage, AppState } from '@/types';

interface WebSocketContextType {
  isConnected: boolean;
  sendMessage: (message: WebSocketMessage) => void;
  appState: AppState;
}

const WebSocketContext = createContext<WebSocketContextType | undefined>(undefined);

const initialAppState: AppState = {
  quantumStatus: {
    qubits: 0,
    coherence: 0,
    gateFidelity: 0,
    temperature: 0,
    errorRate: 0,
    isConnected: false,
    lastUpdate: new Date(),
  },
  portfolio: [],
  controls: {
    riskTolerance: 50,
    targetReturn: 8,
    esgWeight: 30,
    maxDrawdown: 15,
    timeHorizon: 12,
    rebalanceFrequency: 30,
  },
  progress: {
    step: 0,
    totalSteps: 0,
    currentStep: '',
    progress: 0,
    estimatedTimeRemaining: 0,
    status: 'idle',
  },
  circuit: {
    gates: [],
    qubits: 0,
    depth: 0,
    currentState: '',
  },
  metrics: {
    totalValue: 0,
    totalReturn: 0,
    sharpeRatio: 0,
    maxDrawdown: 0,
    volatility: 0,
    beta: 0,
    alpha: 0,
    informationRatio: 0,
    quantumEnhancement: 0,
  },
  isConnected: false,
};

export function WebSocketProvider({ children }: { children: ReactNode }) {
  const [socket, setSocket] = useState<WebSocket | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [appState, setAppState] = useState<AppState>(initialAppState);

  useEffect(() => {
    // In a real application, this would connect to your WebSocket server
    // For demo purposes, we'll simulate WebSocket behavior
    const mockSocket = {
      send: (data: string) => {
        console.log('Mock WebSocket send:', data);
      },
      close: () => {
        console.log('Mock WebSocket closed');
      },
    } as WebSocket;

    setSocket(mockSocket);
    setIsConnected(true);

    // Simulate real-time updates
    const interval = setInterval(() => {
      setAppState(prev => ({
        ...prev,
        quantumStatus: {
          ...prev.quantumStatus,
          qubits: Math.floor(Math.random() * 50) + 20,
          coherence: Math.random() * 100,
          gateFidelity: 95 + Math.random() * 5,
          temperature: Math.random() * 0.1,
          errorRate: Math.random() * 0.01,
          lastUpdate: new Date(),
        },
        metrics: {
          ...prev.metrics,
          totalValue: 1000000 + Math.random() * 50000,
          totalReturn: 5 + Math.random() * 10,
          sharpeRatio: 1.2 + Math.random() * 0.8,
          quantumEnhancement: 15 + Math.random() * 10,
        },
      }));
    }, 2000);

    return () => {
      clearInterval(interval);
      mockSocket.close();
    };
  }, []);

  const sendMessage = (message: WebSocketMessage) => {
    if (socket && isConnected) {
      socket.send(JSON.stringify(message));
    }
  };

  return (
    <WebSocketContext.Provider value={{ isConnected, sendMessage, appState }}>
      {children}
    </WebSocketContext.Provider>
  );
}

export function useWebSocket() {
  const context = useContext(WebSocketContext);
  if (context === undefined) {
    throw new Error('useWebSocket must be used within a WebSocketProvider');
  }
  return context;
} 