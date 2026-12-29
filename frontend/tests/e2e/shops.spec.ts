import AxeBuilder from '@axe-core/playwright';
import { expect, type Page, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

async function expectAccessible(page: Page) {
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
}

test('a shop is chosen, and the basket says roughly what it costs', async ({ page }) => {
  test.setTimeout(60_000);
  await join(page, invite(), newHandle('shopper'));
  await page.goto('/recipes/ratatouille');
  await page.getByRole('button', { name: 'Push to basket' }).click();
  await page.getByRole('link', { name: /Basket.*recipes inside: 1/ }).click();

  const bill = page.getByRole('region', { name: 'What it will cost' });
  await bill.getByLabel('Name of the shop').fill('Corner Market');
  await bill.getByLabel('Country').selectOption('FR');
  await expect(bill.getByLabel('Currency')).toHaveValue('EUR');
  await expectAccessible(page);
  await bill.getByRole('button', { name: 'Add this shop' }).click();
  await expect(bill.getByText('No price is known yet for this shop.')).toBeVisible();

  // By hand first, at 320 pixels as on an old phone.
  await page.setViewportSize({ width: 320, height: 800 });
  await page.getByText('no price yet').first().click();
  const price = page.getByRole('group', { name: /^The price of/ }).first();
  await price.getByLabel('Price in EUR').fill('4');
  await price.getByRole('button', { name: 'Keep this price' }).click();
  await expect(bill.getByText(/^About €/)).toBeVisible();
  await expect(bill.getByText(/Not counted/)).toBeVisible();
  await expectAccessible(page);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);

  // Then online, by the model of the site.
  await bill.getByRole('button', { name: 'Find the prices online' }).click();
  await expect(bill.getByText(/^Found: /)).toBeVisible({ timeout: 30_000 });
  await expect(page.getByText(/^about €/).nth(1)).toBeVisible();
  await page
    .getByText(/^about €/)
    .nth(1)
    .click();
  await expectAccessible(page);
  await page.screenshot({
    path: `test-results/shop-${test.info().project.name}.png`,
    fullPage: true,
  });

  // The next visit starts with the same shop.
  await page.reload();
  await expect(bill.getByText(/^About €/)).toBeVisible();
});
