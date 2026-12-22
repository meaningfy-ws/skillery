import { expect, test } from '@playwright/test'

test('a request is opened from the list and closed again', async ({ page }) => {
  await page.goto('/')

  await expect(page.getByRole('heading', { level: 1, name: 'Requests' })).toBeVisible()
  await expect(page.getByRole('listitem')).toHaveCount(2)

  await page.getByRole('button', { name: 'Renew the domain name' }).click()

  await expect(page.getByRole('heading', { level: 1, name: 'Renew the domain name' })).toBeVisible()
  await expect(page.getByRole('definition')).toHaveText(['approved', '2026-12-03', '30'])

  await page.getByRole('button', { name: 'Back to requests' }).click()

  await expect(page.getByRole('heading', { level: 1, name: 'Requests' })).toBeVisible()
})
