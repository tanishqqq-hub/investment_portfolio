import { expect, test } from '@playwright/test'

function uniqueEmail() {
  return `browser-${crypto.randomUUID()}@example.test`
}

test('registers an account and signs in', async ({ page }) => {
  const email = uniqueEmail()
  const password = 'Browser!TestPassword123'

  await page.goto('/signup')
  await page.getByLabel('Full Name').fill('Browser Test Investor')
  await page.getByLabel('Email Address').fill(email)
  await page.getByLabel('Age').fill('32')
  await page.locator('#password').fill(password)
  await page.locator('#confirmPassword').fill(password)
  await page.getByRole('button', { name: 'Create Account' }).click()

  await expect(page).toHaveURL(/\/login$/)
  await expect(page.getByRole('alert')).toContainText('Account created')

  await page.getByLabel('Email Address').fill(email)
  await page.locator('#password').fill(password)
  await page.getByRole('button', { name: 'Authenticate' }).click()

  await expect(page).toHaveURL(/\/dashboard$/)
  await expect(page.getByRole('heading', { name: 'Asset Configuration' })).toBeVisible()
})

test('blocks protected access and rejects invalid credentials', async ({ page }) => {
  await page.goto('/dashboard')
  await expect(page).toHaveURL(/\/login$/)

  await page.getByLabel('Email Address').fill('missing@example.test')
  await page.locator('#password').fill('Wrong!Password123')
  await page.getByRole('button', { name: 'Authenticate' }).click()

  await expect(page.getByRole('alert')).toContainText('Invalid email or password')
  await expect(page).toHaveURL(/\/login$/)
})
