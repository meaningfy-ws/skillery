import { expect, test } from '@playwright/test'

test('the home screen says that there are no screens yet', async ({ page }) => {
  await page.goto('/')

  await expect(page.getByRole('heading', { level: 1, name: 'Home' })).toBeVisible()
  await expect(page.getByRole('main')).toContainText('No screens yet.')
})
