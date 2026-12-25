import { readFileSync } from 'node:fs'
import { expect, test, type Page } from '@playwright/test'

const url = new URL('../index.html', import.meta.url).href

/**
 * Open the page with every list of the data emptied, for a screen's "no typed rows" test: a row
 * typed into `app.js` still shows, so `main li, main tbody tr` must count 0.
 */
async function openEmptied(page: Page) {
  const text = readFileSync(new URL('../data.js', import.meta.url), 'utf-8')
  const json = text.replace(/^window\.DATA = |;\n$/g, '')
  const emptied: unknown = JSON.parse(json, (_, value) => (Array.isArray(value) ? [] : value))
  // Set before the page's scripts run and read-only, so that data.js cannot replace it.
  await page.addInitScript((value) => Object.defineProperty(window, 'DATA', { value }), emptied)
  await page.goto(url)
}

test('the home screen says that there are no screens yet', async ({ page }) => {
  await page.goto(url)

  await expect(page.getByRole('heading', { level: 1, name: 'Home' })).toBeVisible()
  await expect(page.getByRole('main')).toContainText('No screens yet.')
})
