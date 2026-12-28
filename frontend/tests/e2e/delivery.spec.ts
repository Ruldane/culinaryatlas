import { expect, test } from '@playwright/test';

test('the page loads without any console error, under a strict content policy', async ({
  page,
}) => {
  const problems: string[] = [];
  page.on('console', (message) => {
    if (['error', 'warning'].includes(message.type())) problems.push(message.text());
  });
  page.on('pageerror', (error) => problems.push(error.message));

  const response = await page.goto('/');
  await expect(page.getByRole('status')).toHaveText('Service online');

  const headers = response?.headers() ?? {};
  expect(headers['content-security-policy']).toContain("default-src 'none'");
  expect(headers['x-content-type-options']).toBe('nosniff');
  expect(problems).toEqual([]);
});

test('API errors come through the web server in the shape of the API', async ({ request }) => {
  const response = await request.get('/api/v1/nothing-here', {
    headers: { 'X-Request-ID': 'e2e-1' },
  });

  expect(response.status()).toBe(404);
  expect(await response.json()).toMatchObject({
    error: { code: 'not_found', request_id: 'e2e-1' },
  });
});

test('a missing asset is a 404, not the home page', async ({ request }) => {
  expect((await request.get('/assets/missing.js')).status()).toBe(404);
});
