import { expect, test } from '@playwright/test'

test('generates a portfolio and verifies persisted allocations', async ({
  page,
  request,
  baseURL,
}) => {
  const email = `portfolio-${crypto.randomUUID()}@example.test`
  const password = 'Browser!TestPassword123'

  await page.goto('/signup')
  await page.getByLabel('Full Name').fill('Portfolio Browser Test')
  await page.getByLabel('Email Address').fill(email)
  await page.getByLabel('Age').fill('35')
  await page.locator('#password').fill(password)
  await page.locator('#confirmPassword').fill(password)
  await page.getByRole('button', { name: 'Create Account' }).click()
  await expect(page).toHaveURL(/\/login$/)

  const loginResponsePromise = page.waitForResponse(
    (response) =>
      response.url().endsWith('/api/login') &&
      response.request().method() === 'POST'
  )
  await page.getByLabel('Email Address').fill(email)
  await page.locator('#password').fill(password)
  await page.getByRole('button', { name: 'Authenticate' }).click()
  const loginResponse = await loginResponsePromise
  expect(loginResponse.ok()).toBeTruthy()
  const { accessToken } = await loginResponse.json()
  await expect(page).toHaveURL(/\/dashboard$/)

  await page.getByLabel('Age').fill('35')
  await page.getByLabel('Existing Holdings').selectOption('none')
  await page.getByLabel('Capital (INR)').fill('10000')
  await page.getByLabel('Duration (Years)').fill('5')
  await page
    .getByRole('radiogroup', { name: 'Risk level' })
    .getByRole('radio', { name: 'Medium' })
    .click()
  await page
    .getByRole('radiogroup', { name: 'Liquidity need' })
    .getByRole('radio', { name: 'Low' })
    .click()
  await page.getByLabel('Execution Strategy').selectOption('monthly')

  const generationResponsePromise = page.waitForResponse(
    (response) =>
      response.url().endsWith('/api/generate-portfolio') &&
      response.request().method() === 'POST'
  )
  await page.getByRole('button', { name: 'Execute Allocation' }).click()
  const generationResponse = await generationResponsePromise
  expect(generationResponse.status()).toBe(201)
  const generated = await generationResponse.json()

  await expect(page).toHaveURL(/\/portfolio$/)
  await expect(page.getByRole('heading', { name: 'Portfolio Analysis' })).toBeVisible()

  const applicationUrl = baseURL ?? 'http://127.0.0.1:8080'
  const readback = await request.get(
    `${applicationUrl}/api/portfolios/${generated.profile_id}`,
    { headers: { Authorization: `Bearer ${accessToken}` } },
  )
  expect(readback.ok()).toBeTruthy()
  const persisted = await readback.json()
  expect(persisted.profile_id).toBe(generated.profile_id)
  expect(persisted.portfolio).toHaveLength(generated.portfolio.length)
  expect(
    persisted.portfolio.reduce(
      (total: number, item: { allocation_pct: number }) => total + item.allocation_pct,
      0
    )
  ).toBe(100)
})
