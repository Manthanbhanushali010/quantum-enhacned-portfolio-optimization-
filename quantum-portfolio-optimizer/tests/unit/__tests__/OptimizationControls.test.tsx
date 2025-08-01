import React from 'react'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { axe, toHaveNoViolations } from 'jest-axe'
import OptimizationControls from '@/components/OptimizationControls'
import { WebSocketProvider } from '@/context/WebSocketContext'

expect.extend(toHaveNoViolations)

const mockWebSocketContext = {
  isConnected: true,
  optimizationParams: {
    riskTolerance: 0.5,
    targetReturn: 0.08,
    esgWeight: 0.3,
    timeHorizon: 5,
    maxDrawdown: 0.15,
  },
  connect: jest.fn(),
  disconnect: jest.fn(),
  sendMessage: jest.fn(),
  updateOptimizationParams: jest.fn(),
}

jest.mock('@/context/WebSocketContext', () => ({
  ...jest.requireActual('@/context/WebSocketContext'),
  useWebSocket: () => mockWebSocketContext,
}))

describe('OptimizationControls Component', () => {
  beforeEach(() => {
    jest.clearAllMocks()
  })

  it('renders all optimization controls correctly', () => {
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    // Check for main heading
    expect(screen.getByText('Optimization Controls')).toBeInTheDocument()

    // Check for all sliders
    expect(screen.getByLabelText(/Risk Tolerance/)).toBeInTheDocument()
    expect(screen.getByLabelText(/Target Return/)).toBeInTheDocument()
    expect(screen.getByLabelText(/ESG Weight/)).toBeInTheDocument()
    expect(screen.getByLabelText(/Time Horizon/)).toBeInTheDocument()
    expect(screen.getByLabelText(/Max Drawdown/)).toBeInTheDocument()

    // Check for algorithm selection
    expect(screen.getByLabelText(/Optimization Algorithm/)).toBeInTheDocument()
  })

  it('displays current parameter values correctly', () => {
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    // Check for displayed values
    expect(screen.getByText('50%')).toBeInTheDocument() // Risk tolerance
    expect(screen.getByText('8%')).toBeInTheDocument() // Target return
    expect(screen.getByText('30%')).toBeInTheDocument() // ESG weight
    expect(screen.getByText('5 years')).toBeInTheDocument() // Time horizon
    expect(screen.getByText('15%')).toBeInTheDocument() // Max drawdown
  })

  it('updates risk tolerance when slider is moved', async () => {
    const user = userEvent.setup()
    
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    const riskSlider = screen.getByLabelText(/Risk Tolerance/)
    
    // Move slider to 75%
    await user.click(riskSlider)
    fireEvent.change(riskSlider, { target: { value: '0.75' } })

    await waitFor(() => {
      expect(screen.getByText('75%')).toBeInTheDocument()
    })

    expect(mockWebSocketContext.updateOptimizationParams).toHaveBeenCalledWith(
      expect.objectContaining({ riskTolerance: 0.75 })
    )
  })

  it('updates target return when slider is moved', async () => {
    const user = userEvent.setup()
    
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    const returnSlider = screen.getByLabelText(/Target Return/)
    
    // Move slider to 12%
    await user.click(returnSlider)
    fireEvent.change(returnSlider, { target: { value: '0.12' } })

    await waitFor(() => {
      expect(screen.getByText('12%')).toBeInTheDocument()
    })

    expect(mockWebSocketContext.updateOptimizationParams).toHaveBeenCalledWith(
      expect.objectContaining({ targetReturn: 0.12 })
    )
  })

  it('updates ESG weight when slider is moved', async () => {
    const user = userEvent.setup()
    
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    const esgSlider = screen.getByLabelText(/ESG Weight/)
    
    // Move slider to 50%
    await user.click(esgSlider)
    fireEvent.change(esgSlider, { target: { value: '0.5' } })

    await waitFor(() => {
      expect(screen.getByText('50%')).toBeInTheDocument()
    })

    expect(mockWebSocketContext.updateOptimizationParams).toHaveBeenCalledWith(
      expect.objectContaining({ esgWeight: 0.5 })
    )
  })

  it('updates time horizon when slider is moved', async () => {
    const user = userEvent.setup()
    
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    const timeSlider = screen.getByLabelText(/Time Horizon/)
    
    // Move slider to 10 years
    await user.click(timeSlider)
    fireEvent.change(timeSlider, { target: { value: '10' } })

    await waitFor(() => {
      expect(screen.getByText('10 years')).toBeInTheDocument()
    })

    expect(mockWebSocketContext.updateOptimizationParams).toHaveBeenCalledWith(
      expect.objectContaining({ timeHorizon: 10 })
    )
  })

  it('updates max drawdown when slider is moved', async () => {
    const user = userEvent.setup()
    
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    const drawdownSlider = screen.getByLabelText(/Max Drawdown/)
    
    // Move slider to 20%
    await user.click(drawdownSlider)
    fireEvent.change(drawdownSlider, { target: { value: '0.2' } })

    await waitFor(() => {
      expect(screen.getByText('20%')).toBeInTheDocument()
    })

    expect(mockWebSocketContext.updateOptimizationParams).toHaveBeenCalledWith(
      expect.objectContaining({ maxDrawdown: 0.2 })
    )
  })

  it('changes optimization algorithm when selected', async () => {
    const user = userEvent.setup()
    
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    const algorithmSelect = screen.getByLabelText(/Optimization Algorithm/)
    
    // Select QAOA algorithm
    await user.selectOptions(algorithmSelect, 'qaoa')

    expect(mockWebSocketContext.sendMessage).toHaveBeenCalledWith({
      type: 'SET_ALGORITHM',
      algorithm: 'qaoa'
    })
  })

  it('starts optimization when start button is clicked', async () => {
    const user = userEvent.setup()
    
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    const startButton = screen.getByRole('button', { name: /Start Optimization/i })
    
    await user.click(startButton)

    expect(mockWebSocketContext.sendMessage).toHaveBeenCalledWith({
      type: 'START_OPTIMIZATION',
      params: mockWebSocketContext.optimizationParams
    })
  })

  it('stops optimization when stop button is clicked', async () => {
    const user = userEvent.setup()
    
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    const stopButton = screen.getByRole('button', { name: /Stop Optimization/i })
    
    await user.click(stopButton)

    expect(mockWebSocketContext.sendMessage).toHaveBeenCalledWith({
      type: 'STOP_OPTIMIZATION'
    })
  })

  it('resets parameters when reset button is clicked', async () => {
    const user = userEvent.setup()
    
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    const resetButton = screen.getByRole('button', { name: /Reset/i })
    
    await user.click(resetButton)

    // Check that default values are restored
    expect(screen.getByText('50%')).toBeInTheDocument() // Risk tolerance
    expect(screen.getByText('8%')).toBeInTheDocument() // Target return
    expect(screen.getByText('30%')).toBeInTheDocument() // ESG weight
    expect(screen.getByText('5 years')).toBeInTheDocument() // Time horizon
    expect(screen.getByText('15%')).toBeInTheDocument() // Max drawdown
  })

  it('handles disconnected state correctly', () => {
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
        <OptimizationControls />
      </WebSocketProvider>
    )

    // Controls should be disabled when disconnected
    const startButton = screen.getByRole('button', { name: /Start Optimization/i })
    expect(startButton).toBeDisabled()
  })

  it('validates parameter ranges correctly', async () => {
    const user = userEvent.setup()
    
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    const riskSlider = screen.getByLabelText(/Risk Tolerance/)
    
    // Try to set invalid value
    fireEvent.change(riskSlider, { target: { value: '1.5' } })

    // Should clamp to maximum value
    await waitFor(() => {
      expect(screen.getByText('100%')).toBeInTheDocument()
    })
  })

  it('has no accessibility violations', async () => {
    const { container } = render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    const results = await axe(container)
    expect(results).toHaveNoViolations()
  })

  it('provides proper ARIA labels for all controls', () => {
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    // Check ARIA labels
    expect(screen.getByLabelText('Risk Tolerance (0-100%)')).toBeInTheDocument()
    expect(screen.getByLabelText('Target Return (0-20%)')).toBeInTheDocument()
    expect(screen.getByLabelText('ESG Weight (0-100%)')).toBeInTheDocument()
    expect(screen.getByLabelText('Time Horizon (1-20 years)')).toBeInTheDocument()
    expect(screen.getByLabelText('Max Drawdown (5-50%)')).toBeInTheDocument()
  })

  it('shows tooltips with parameter descriptions', async () => {
    const user = userEvent.setup()
    
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    // Hover over risk tolerance info icon
    const riskInfo = screen.getByLabelText(/Risk tolerance information/i)
    await user.hover(riskInfo)

    // Should show tooltip
    await waitFor(() => {
      expect(screen.getByText(/Higher values indicate higher risk tolerance/)).toBeInTheDocument()
    })
  })

  it('applies correct styling classes', () => {
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    const controlsCard = screen.getByTestId('optimization-controls-card')
    expect(controlsCard).toHaveClass('bg-gradient-to-br')
    expect(controlsCard).toHaveClass('from-blue-900')
    expect(controlsCard).toHaveClass('to-purple-900')
  })

  it('debounces parameter updates to avoid excessive API calls', async () => {
    jest.useFakeTimers()
    
    const user = userEvent.setup({ delay: null })
    
    render(
      <WebSocketProvider>
        <OptimizationControls />
      </WebSocketProvider>
    )

    const riskSlider = screen.getByLabelText(/Risk Tolerance/)
    
    // Rapidly change the slider
    for (let i = 0; i < 5; i++) {
      fireEvent.change(riskSlider, { target: { value: `0.${i + 1}` } })
    }

    // Fast-forward timers
    jest.runAllTimers()

    // Should only call updateOptimizationParams once with the final value
    expect(mockWebSocketContext.updateOptimizationParams).toHaveBeenCalledTimes(1)
    expect(mockWebSocketContext.updateOptimizationParams).toHaveBeenCalledWith(
      expect.objectContaining({ riskTolerance: 0.5 })
    )

    jest.useRealTimers()
  })
}) 