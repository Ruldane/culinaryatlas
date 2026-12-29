import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

test('lists and recipes open without network, and a tick is told later', async ({
  page,
  context,
}) => {
  test.setTimeout(90_000);
  await join(page, invite(), newHandle('pocket'));
  await page.goto('/shopping');
  await page.getByLabel('Name of the list').fill('Market');
  await page.getByRole('button', { name: 'Start a list' }).click();
  await page.getByLabel('What to buy').fill('Leeks');
  await page.getByRole('button', { name: 'Add to the list' }).click();
  const leeks = page.getByRole('checkbox', { name: 'Leeks' });
  await expect(leeks).toBeVisible();
  const market = page.url();
  // The worker must be in charge of the page before anything passes through it.
  await page.waitForFunction(() => navigator.serviceWorker.controller !== null);
  await page.reload();
  await expect(leeks).toBeVisible();
  await page.goto('/recipes/ratatouille');
  await expect(page.getByRole('heading', { level: 1 })).toHaveText(/ratatouille/i);
  await page.goto('/pocket');
  await expect(page.getByRole('link', { name: /ratatouille/i })).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);

  await context.setOffline(true);
  await page.goto(market);
  await expect(page.getByRole('link', { name: /No network/ })).toBeVisible();
  await leeks.click();
  await expect(leeks).toBeChecked();
  await expect(page.getByText('Ticks that wait for the network: 1')).toBeVisible();
  await page.goto('/recipes/ratatouille');
  await expect(page.getByRole('heading', { level: 1 })).toHaveText(/ratatouille/i);
  await page.setViewportSize({ width: 320, height: 800 });
  await page.screenshot({ path: `test-results/pocket-${test.info().project.name}.png` });
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);

  await context.setOffline(false);
  await expect(page.getByText(/Ticks that wait/)).toHaveCount(0);
  await page.goto(market);
  await expect(leeks).toBeChecked();

  await page.goto('/account');
  await page.getByRole('button', { name: 'Sign out' }).click();
  await expect(page.getByRole('link', { name: 'Sign in' }).first()).toBeVisible();
  const left = () =>
    page.evaluate(async () => {
      const names = await caches.keys();
      const kept = names.filter((name) => name.startsWith('kept'));
      const files = await Promise.all(
        kept.map(async (name) => (await (await caches.open(name)).keys()).map(({ url }) => url)),
      );
      return files.flat().filter((url) => url.includes('/me/') || url.includes('/recipes/'));
    });
  await expect.poll(left).toEqual([]);
});
