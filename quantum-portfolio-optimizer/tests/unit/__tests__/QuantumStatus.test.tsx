import React from 'react'
import { render, screen, waitFor } from '@testing-library/react'
import { axe, toHaveNoViolations } from 'jest-axe'
import QuantumStatus from '@/components/QuantumStatus'
import { WebSocketProvider } from '@/context/WebSocketContext'

// Extend Jest matchers for accessibility testing
expect.extend(toHaveNoViolations)

// Mock the WebSocket context
const mockWebSocketContext = {
  isConnected: true,
  quantumStatus: {
    qubits: 50,
    coherence: 0.95,
    gateFidelity: 0.99,
    temperature: 0.015,
    errorRate: 0.001,
    lastCalibration: new Date().toISOString(),
  },
  connect: jest.fn(),
  disconnect: jest.fn(),
  sendMessage: jest.fn(),
}

jest.mock('@/context/WebSocketContext', () => ({
  ...jest.requireActual('@/context/WebSocketContext'),
  useWebSocket: () => mockWebSocketContext,
}))

describe('QuantumStatus Component', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('renders quantum status information correctly', () => {
    render(
      <WebSocketProvider>
        <QuantumStatus />
      </WebSocketProvider>
    )

    // Check for main heading
    expect(screen.getByText('Quantum Computing Status')).toBeInTheDocument()

    // Check for status indicators
    expect(screen.getByText('Qubits Available')).toBeInTheDocument()
    expect(screen.getByText('Coherence Time')).toBeInTheDocument()
    expect(screen.getByText('Gate Fidelity')).toBeInTheDocument()
    expect(screen.getByText('Temperature')).toBeInTheDocument()
    expect(screen.getByText('Error Rate')).toBeInTheDocument()

    // Check for values
    expect(screen.getByText('50')).toBeInTheDocument()
    expect(screen.getByText('95%')).toBeInTheDocument()
    expect(screen.getByText('99%')).toBeInTheDocument()
    expect(screen.getByText('15 mK')).toBeInTheDocument()
    expect(screen.getByText('0.1%')).toBeInTheDocument()
  })

  it('displays connection status correctly', () => {
    render(
      <WebSocketProvider>
        <QuantumStatus />
      </WebSocketProvider>
    )

    // Check for connection status
    const statusIndicator = screen.getByTestId('connection-status')
    expect(statusIndicator).toBeInTheDocument()
    expect(statusIndicator).toHaveClass('bg-green-500')
  })

  it('displays disconnected state correctly', () => {
    const disconnectedContext = {
      ...mockWebSocketContext,
      isConnected: false,
    }

    jest.doMock('@/context/WebSocketContext', () => ({
      ...jest.requireActual('@/context/WebSocketContext'),
      useWebSocket: () => disconnectedContext,
    }))

    render(
      <WebSocketProvider>
        <QuantumStatus />
      </WebSocketProvider>
    )

    const statusIndicator = screen.getByTestId('connection-status')
    expect(statusIndicator).toHaveClass('bg-red-500')
  })

  it('updates values in real-time', async () => {
    render(
      <WebSocketProvider>
        <QuantumStatus />
      </WebSocketProvider>
    )

    // Initial values
    expect(screen.getByText('50')).toBeInTheDocument()

    // Simulate real-time update
    mockWebSocketContext.quantumStatus.qubits = 75

    await waitFor(() => {
      expect(screen.getByText('75')).toBeInTheDocument()
    })
  })

  it('handles missing quantum status data gracefully', () => {
    const contextWithoutStatus = {
      ...mockWebSocketContext,
      quantumStatus: null,
    }

    jest.doMock('@/context/WebSocketContext', () => ({
      ...jest.requireActual('@/context/WebSocketContext'),
      useWebSocket: () => contextWithoutStatus,
    }))

    render(
      <WebSocketProvider>
        <QuantumStatus />
      </WebSocketProvider>
    )

    // Should still render the component
    expect(screen.getByText('Quantum Computing Status')).toBeInTheDocument()
    
    // Should show loading or default values
    expect(screen.getByText('--')).toBeInTheDocument()
  })

  it('formats temperature correctly', () => {
    render(
      <WebSocketProvider>
        <QuantumStatus />
      </WebSocketProvider>
    )

    // Check temperature formatting
    expect(screen.getByText('15 mK')).toBeInTheDocument()
  })

  it('formats error rate correctly', () => {
    render(
      <WebSocketProvider>
        <QuantumStatus />
      </WebSocketProvider>
    )

    // Check error rate formatting
    expect(screen.getByText('0.1%')).toBeInTheDocument()
  })

  it('has no accessibility violations', async () => {
    const { container } = render(
      <WebSocketProvider>
        <QuantumStatus />
      </WebSocketProvider>
    )

    const results = await axe(container)
    expect(results).toHaveNoViolations()
  })

  it('is keyboard navigable', () => {
    render(
      <WebSocketProvider>
        <QuantumStatus />
      </WebSocketProvider>
    )

    // Check that all interactive elements are focusable
    const focusableElements = screen.getAllByRole('button')
    focusableElements.forEach(element => {
      expect(element).toHaveAttribute('tabindex')
    })
  })

  it('displays last calibration time', () => {
    render(
      <WebSocketProvider>
        <QuantumStatus />
      </WebSocketProvider>
    )

    // Check for calibration time
    expect(screen.getByText(/Last Calibration/)).toBeInTheDocument()
  })

  it('handles extreme values correctly', () => {
    const extremeContext = {
      ...mockWebSocketContext,
      quantumStatus: {
        ...mockWebSocketContext.quantumStatus,
        qubits: 1000,
        coherence: 0.999,
        gateFidelity: 0.9999,
        temperature: 0.001,
        errorRate: 0.0001,
      },
    }

    jest.doMock('@/context/WebSocketContext', () => ({
      ...jest.requireActual('@/context/WebSocketContext'),
      useWebSocket: () => extremeContext,
    }))

    render(
      <WebSocketProvider>
        <QuantumStatus />
      </WebSocketProvider>
    )

    // Should handle large numbers
    expect(screen.getByText('1,000')).toBeInTheDocument()
    
    // Should handle very small numbers
    expect(screen.getByText('99.99%')).toBeInTheDocument()
  })

  it('applies correct CSS classes for status indicators', () => {
    render(
      <WebSocketProvider>
        <QuantumStatus />
      </WebSocketProvider>
    )

    // Check for quantum-themed classes
    const statusCard = screen.getByTestId('quantum-status-card')
    expect(statusCard).toHaveClass('bg-gradient-to-br')
    expect(statusCard).toHaveClass('from-purple-900')
    expect(statusCard).toHaveClass('to-blue-900')
  })

  it('renders with proper ARIA labels', () => {
    render(
      <WebSocketProvider>
        <QuantumStatus />
      </WebSocketProvider>
    )

    // Check for ARIA labels
    expect(screen.getByLabelText('Quantum Computing Status')).toBeInTheDocument()
    expect(screen.getByLabelText('Connection Status')).toBeInTheDocument()
  })
}) 