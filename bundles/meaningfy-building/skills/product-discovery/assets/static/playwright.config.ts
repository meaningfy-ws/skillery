import { defineConfig, devices } from '@playwright/test'

// No web server: the tests open the page as a file, as the person does.
export default defineConfig({
  testDir: 'tests',
  forbidOnly: true,
  retries: 0,
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
})
