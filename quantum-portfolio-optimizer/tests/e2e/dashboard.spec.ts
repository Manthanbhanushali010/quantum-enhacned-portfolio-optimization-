import { test, expect } from '@playwright/test'

test.describe('Quantum Portfolio Optimization Dashboard', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to the dashboard
    await page.goto('/')
    
    // Wait for the page to load
    await page.waitForLoadState('networkidle')
  })

  test('should display all main dashboard components', async ({ page }) => {
    // Check for main dashboard elements
    await expect(page.getByRole('heading', { name: 'Quantum Portfolio Optimizer' })).toBeVisible()
    
    // Check for quantum status section
    await expect(page.getByText('Quantum Computing Status')).toBeVisible()
    await expect(page.getByText('Qubits Available')).toBeVisible()
    await expect(page.getByText('Coherence Time')).toBeVisible()
    await expect(page.getByText('Gate Fidelity')).toBeVisible()
    
    // Check for optimization controls
    await expect(page.getByText('Optimization Controls')).toBeVisible()
    await expect(page.getByLabelText(/Risk Tolerance/)).toBeVisible()
    await expect(page.getByLabelText(/Target Return/)).toBeVisible()
    await expect(page.getByLabelText(/ESG Weight/)).toBeVisible()
    
    // Check for portfolio allocation
    await expect(page.getByText('Portfolio Allocation')).toBeVisible()
    
    // Check for quantum circuit
    await expect(page.getByText('Quantum Circuit')).toBeVisible()
    
    // Check for progress tracker
    await expect(page.getByText('Optimization Progress')).toBeVisible()
    
    // Check for metrics display
    await expect(page.getByText('Portfolio Metrics')).toBeVisible()
  })

  test('should allow adjusting optimization parameters', async ({ page }) => {
    // Get the risk tolerance slider
    const riskSlider = page.getByLabelText(/Risk Tolerance/)
    
    // Check initial value
    await expect(page.getByText('50%')).toBeVisible()
    
    // Adjust risk tolerance
    await riskSlider.fill('75')
    await expect(page.getByText('75%')).toBeVisible()
    
    // Adjust target return
    const returnSlider = page.getByLabelText(/Target Return/)
    await returnSlider.fill('12')
    await expect(page.getByText('12%')).toBeVisible()
    
    // Adjust ESG weight
    const esgSlider = page.getByLabelText(/ESG Weight/)
    await esgSlider.fill('50')
    await expect(page.getByText('50%')).toBeVisible()
  })

  test('should start and stop optimization', async ({ page }) => {
    // Click start optimization button
    const startButton = page.getByRole('button', { name: /Start Optimization/i })
    await startButton.click()
    
    // Check that optimization started
    await expect(page.getByText('Optimization in Progress')).toBeVisible()
    
    // Wait a moment for progress to update
    await page.waitForTimeout(2000)
    
    // Check that progress is being tracked
    await expect(page.getByText(/Progress:/)).toBeVisible()
    
    // Click stop optimization button
    const stopButton = page.getByRole('button', { name: /Stop Optimization/i })
    await stopButton.click()
    
    // Check that optimization stopped
    await expect(page.getByText('Optimization Stopped')).toBeVisible()
  })

  test('should display real-time portfolio updates', async ({ page }) => {
    // Start optimization
    const startButton = page.getByRole('button', { name: /Start Optimization/i })
    await startButton.click()
    
    // Wait for portfolio updates
    await page.waitForTimeout(3000)
    
    // Check that portfolio allocation is updated
    await expect(page.getByText('AAPL')).toBeVisible()
    await expect(page.getByText('GOOGL')).toBeVisible()
    await expect(page.getByText('MSFT')).toBeVisible()
    
    // Check that allocation percentages are displayed
    await expect(page.getByText(/\d+\.\d+%/)).toBeVisible()
  })

  test('should show quantum circuit visualization', async ({ page }) => {
    // Check that quantum circuit is visible
    await expect(page.getByText('Quantum Circuit')).toBeVisible()
    
    // Check for circuit elements
    await expect(page.locator('canvas')).toBeVisible()
    
    // Check for circuit controls
    await expect(page.getByText('Circuit Depth')).toBeVisible()
    await expect(page.getByText('Gate Count')).toBeVisible()
  })

  test('should display portfolio metrics correctly', async ({ page }) => {
    // Check for key metrics
    await expect(page.getByText('Expected Return')).toBeVisible()
    await expect(page.getByText('Volatility')).toBeVisible()
    await expect(page.getByText('Sharpe Ratio')).toBeVisible()
    await expect(page.getByText('Max Drawdown')).toBeVisible()
    
    // Check that metric values are displayed
    await expect(page.getByText(/\d+\.\d+%/)).toBeVisible()
  })

  test('should handle WebSocket connection status', async ({ page }) => {
    // Check connection status indicator
    const statusIndicator = page.locator('[data-testid="connection-status"]')
    await expect(statusIndicator).toBeVisible()
    
    // Check that it shows connected state
    await expect(statusIndicator).toHaveClass(/bg-green-500/)
  })

  test('should be responsive on mobile devices', async ({ page }) => {
    // Set mobile viewport
    await page.setViewportSize({ width: 375, height: 667 })
    
    // Check that all components are still visible
    await expect(page.getByText('Quantum Portfolio Optimizer')).toBeVisible()
    await expect(page.getByText('Quantum Computing Status')).toBeVisible()
    await expect(page.getByText('Optimization Controls')).toBeVisible()
    
    // Check that sliders are still accessible
    await expect(page.getByLabelText(/Risk Tolerance/)).toBeVisible()
    await expect(page.getByLabelText(/Target Return/)).toBeVisible()
  })

  test('should handle algorithm selection', async ({ page }) => {
    // Select different optimization algorithm
    const algorithmSelect = page.getByLabelText(/Optimization Algorithm/)
    await algorithmSelect.selectOption('qaoa')
    
    // Check that selection is reflected
    await expect(algorithmSelect).toHaveValue('qaoa')
    
    // Select another algorithm
    await algorithmSelect.selectOption('vqe')
    await expect(algorithmSelect).toHaveValue('vqe')
  })

  test('should reset parameters correctly', async ({ page }) => {
    // Adjust a parameter first
    const riskSlider = page.getByLabelText(/Risk Tolerance/)
    await riskSlider.fill('80')
    await expect(page.getByText('80%')).toBeVisible()
    
    // Click reset button
    const resetButton = page.getByRole('button', { name: /Reset/i })
    await resetButton.click()
    
    // Check that parameters are reset to defaults
    await expect(page.getByText('50%')).toBeVisible() // Risk tolerance
    await expect(page.getByText('8%')).toBeVisible() // Target return
    await expect(page.getByText('30%')).toBeVisible() // ESG weight
  })

  test('should show optimization progress with animations', async ({ page }) => {
    // Start optimization
    const startButton = page.getByRole('button', { name: /Start Optimization/i })
    await startButton.click()
    
    // Check for progress animation
    const progressBar = page.locator('[data-testid="progress-bar"]')
    await expect(progressBar).toBeVisible()
    
    // Wait for progress to update
    await page.waitForTimeout(2000)
    
    // Check that progress percentage is displayed
    await expect(page.getByText(/\d+%/)).toBeVisible()
  })

  test('should handle error states gracefully', async ({ page }) => {
    // Simulate WebSocket disconnection by modifying the page
    await page.evaluate(() => {
      // Mock WebSocket disconnection
      window.dispatchEvent(new Event('offline'))
    })
    
    // Check that error state is handled
    await expect(page.getByText(/Connection Lost/i)).toBeVisible()
    
    // Check that controls are disabled
    const startButton = page.getByRole('button', { name: /Start Optimization/i })
    await expect(startButton).toBeDisabled()
  })

  test('should export portfolio data', async ({ page }) => {
    // Start optimization to generate data
    const startButton = page.getByRole('button', { name: /Start Optimization/i })
    await startButton.click()
    
    // Wait for data to be generated
    await page.waitForTimeout(3000)
    
    // Click export button
    const exportButton = page.getByRole('button', { name: /Export/i })
    await exportButton.click()
    
    // Check that download dialog appears
    const downloadPromise = page.waitForEvent('download')
    await downloadPromise
  })

  test('should filter and sort portfolio assets', async ({ page }) => {
    // Start optimization to populate portfolio
    const startButton = page.getByRole('button', { name: /Start Optimization/i })
    await startButton.click()
    
    // Wait for portfolio to populate
    await page.waitForTimeout(3000)
    
    // Check for filter controls
    await expect(page.getByText('Filter Assets')).toBeVisible()
    
    // Apply filter
    const filterInput = page.getByPlaceholder(/Search assets/i)
    await filterInput.fill('AAPL')
    
    // Check that only AAPL is visible
    await expect(page.getByText('AAPL')).toBeVisible()
    await expect(page.getByText('GOOGL')).not.toBeVisible()
  })

  test('should show detailed asset information on hover', async ({ page }) => {
    // Start optimization to populate portfolio
    const startButton = page.getByRole('button', { name: /Start Optimization/i })
    await startButton.click()
    
    // Wait for portfolio to populate
    await page.waitForTimeout(3000)
    
    // Hover over an asset
    const assetCard = page.getByText('AAPL').first()
    await assetCard.hover()
    
    // Check that tooltip appears with detailed information
    await expect(page.getByText(/Market Cap:/)).toBeVisible()
    await expect(page.getByText(/Beta:/)).toBeVisible()
    await expect(page.getByText(/P/E Ratio:/)).toBeVisible()
  })

  test('should handle keyboard navigation', async ({ page }) => {
    // Focus on the first interactive element
    await page.keyboard.press('Tab')
    
    // Navigate through all interactive elements
    const focusableElements = [
      'Risk Tolerance',
      'Target Return',
      'ESG Weight',
      'Start Optimization'
    ]
    
    for (const elementText of focusableElements) {
      await expect(page.getByLabelText(new RegExp(elementText, 'i'))).toBeFocused()
      await page.keyboard.press('Tab')
    }
  })

  test('should maintain state across page refreshes', async ({ page }) => {
    // Adjust a parameter
    const riskSlider = page.getByLabelText(/Risk Tolerance/)
    await riskSlider.fill('75')
    
    // Refresh the page
    await page.reload()
    
    // Check that the parameter value is preserved (if using localStorage)
    await expect(page.getByText('75%')).toBeVisible()
  })

  test('should show loading states during data fetching', async ({ page }) => {
    // Check for loading indicators
    await expect(page.getByText(/Loading/i)).toBeVisible()
    
    // Wait for loading to complete
    await page.waitForLoadState('networkidle')
    
    // Check that loading indicators are gone
    await expect(page.getByText(/Loading/i)).not.toBeVisible()
  })

  test('should handle concurrent optimizations', async ({ page }) => {
    // Start first optimization
    const startButton = page.getByRole('button', { name: /Start Optimization/i })
    await startButton.click()
    
    // Try to start another optimization
    await startButton.click()
    
    // Check that only one optimization is running
    await expect(page.getByText('Optimization in Progress')).toBeVisible()
    
    // Check that start button is disabled
    await expect(startButton).toBeDisabled()
  })
}) 