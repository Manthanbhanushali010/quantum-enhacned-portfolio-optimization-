import { chromium, FullConfig } from '@playwright/test'

async function globalSetup(config: FullConfig) {
  const browser = await chromium.launch()
  const page = await browser.newPage()
  
  // Set up any global test data or state
  console.log('Setting up global test environment...')
  
  // Mock WebSocket server for tests
  await page.goto('http://localhost:3000')
  
  // Wait for the application to load
  await page.waitForLoadState('networkidle')
  
  // Set up any required test data
  await page.evaluate(() => {
    // Mock localStorage with test data
    localStorage.setItem('test-portfolio', JSON.stringify({
      assets: [
        { symbol: 'AAPL', allocation: 0.25, price: 150.0 },
        { symbol: 'GOOGL', allocation: 0.30, price: 2800.0 },
        { symbol: 'MSFT', allocation: 0.25, price: 300.0 },
        { symbol: 'TSLA', allocation: 0.20, price: 800.0 }
      ],
      metrics: {
        expectedReturn: 0.12,
        volatility: 0.18,
        sharpeRatio: 0.67,
        maxDrawdown: 0.15
      }
    }))
    
    // Mock quantum status
    localStorage.setItem('quantum-status', JSON.stringify({
      qubits: 50,
      coherence: 0.95,
      gateFidelity: 0.99,
      temperature: 0.015,
      errorRate: 0.001,
      lastCalibration: new Date().toISOString()
    }))
  })
  
  await browser.close()
  console.log('Global setup completed')
}

export default globalSetup 