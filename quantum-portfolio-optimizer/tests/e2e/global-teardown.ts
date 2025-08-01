import { chromium, FullConfig } from '@playwright/test'

async function globalTeardown(config: FullConfig) {
  const browser = await chromium.launch()
  const page = await browser.newPage()
  
  console.log('Cleaning up global test environment...')
  
  // Clean up test data
  await page.goto('http://localhost:3000')
  
  await page.evaluate(() => {
    // Clear test data from localStorage
    localStorage.removeItem('test-portfolio')
    localStorage.removeItem('quantum-status')
    
    // Clear any other test-related data
    const keysToRemove = []
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i)
      if (key && key.startsWith('test-')) {
        keysToRemove.push(key)
      }
    }
    
    keysToRemove.forEach(key => localStorage.removeItem(key))
  })
  
  await browser.close()
  console.log('Global teardown completed')
}

export default globalTeardown 