import { execFileSync } from 'node:child_process';

import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

/** Use the site from a real MCP client, in a container beside it. */
function runSession(token: string): Record<string, unknown> {
  const output = execFileSync(
    'docker',
    [
      ...['compose', '--progress', 'quiet', '-f', '../compose.test.yaml'],
      ...['--profile', 'tools', 'run', '--rm', '--no-deps', '-T'],
      ...['-e', 'CULINARY_API_URL=http://api:8000', '-e', 'CULINARY_API_TOKEN'],
      ...['mcp-tools', 'python', '-m', 'tests.live'],
    ],
    { encoding: 'utf8', env: { ...process.env, CULINARY_API_TOKEN: token } },
  );
  return JSON.parse(output) as Record<string, unknown>;
}

test('a program with a token searches and adapts, and publishes nothing', async ({ page }) => {
  test.slow();
  await join(page, invite(), newHandle('mcp'));
  await page.goto('/our-home');
  await page.getByLabel('Name on the door').fill('Rue des Lilas');
  await page.getByRole('button', { name: 'Start our home' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Rue des Lilas');
  await page.goto('/account');
  await page.getByRole('link', { name: 'Access for other programs' }).click();
  await page.getByLabel('What is it for?').fill('My helper');
  await page.getByLabel('Ask the assistant for me, and read its answers').check();
  await page.getByLabel(/^Read my little wonders/).check();
  await page.getByLabel(/^Add to them for me/).check();
  await page.getByLabel(/^Read what I keep at home/).check();
  await page.getByLabel(/^Add to what I keep at home/).check();
  await page.getByRole('button', { name: 'Create a token' }).click();
  const token = (await page.locator('code').textContent()) ?? '';
  expect(token).toMatch(/^culinary_/);
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);

  const seen = runSession(token);

  expect(seen).toMatchObject({
    slug: 'potato-tortilla',
    title: 'Potato tortilla',
    status: 'succeeded',
    adapted: 'Potato tortilla, adapted',
    origin: 'ai',
  });
  expect(seen.matches).toBeGreaterThan(0);
  expect(seen.wonders).toMatchObject({
    lost_dish: 'Potato tortilla',
    cooked: 1,
    duels: true,
    weather: 4,
    dinner: expect.stringContaining('/together#token='),
    card: expect.stringContaining('/card#token='),
    restaurant: expect.stringContaining('/table-for-you#token='),
    ghost: [1, null, 'no'],
    capsule: expect.stringContaining('/capsule#token='),
    past: expect.arrayContaining(['Potato']),
  });

  const ours = 'potato-tortilla';
  expect(seen.household).toEqual({
    pantry: ['eggs'],
    waste: true,
    plan: [ours],
    lists: ['Friday'],
    ticked: [true],
    reminders: true,
    journal: true,
    stamps: true,
    favorites: [ours],
    ideas: true,
    table: true,
    steps: true,
    basket: true,
    shop: ['Corner Market', 'EUR'],
    receipt: [true, true],
    batch: [6, true],
    book: true,
    lessons: ['Simmer', true],
    dish: [true, true],
    priced: ['program', true],
    searched: 'succeeded',
    home: 'Rue des Lilas',
    vote: [3, true],
  });

  // The answer waits in the conversations of the person, and nowhere public.
  await page.goto('/assistant');
  await page.getByRole('link', { name: 'without eggs' }).click();
  await expect(page.getByText('Potato tortilla, adapted')).toBeVisible();
  const found = await page.request.get('/api/v1/recipes?query=adapted');
  expect(((await found.json()) as { total: number }).total).toBe(0);

  await page.goto('/account/tokens');
  await expect(page.getByText(/Last used on/)).toBeVisible();
  await page.getByRole('button', { name: 'Revoke My helper' }).click();
  await page.getByRole('button', { name: 'Revoke it' }).click();
  await expect(page.getByText('Last used on')).toBeHidden();
  const refused = await page.request.get('/api/v1/recipes', {
    headers: { Authorization: `Bearer ${token}` },
  });
  expect(refused.status()).toBe(401);
});
