import { defineConfig, devices } from '@playwright/test'

const url = 'http://localhost:4173'

export default defineConfig({
  testDir: 'tests',
  retries: 0,
  use: { baseURL: url },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  // `preview` builds first, so the tests always run on a fresh mock build.
  webServer: { command: 'npm run preview', url, reuseExistingServer: false },
})
