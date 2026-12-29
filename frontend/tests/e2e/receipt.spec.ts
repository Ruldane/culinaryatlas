import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

test('a receipt written by hand fills the pantry, and a plate then has a price', async ({
  page,
}) => {
  test.setTimeout(60_000);
  await join(page, invite(), newHandle('receipt'));
  await page.setViewportSize({ width: 320, height: 800 });
  await page.goto('/receipt');
  await page.getByRole('button', { name: 'Write the lines by hand' }).click();
  await page.getByLabel('Name of the shop').fill('Corner Market');
  await page.getByLabel('Country').selectOption('FR');
  await page.getByRole('button', { name: 'Add this shop' }).click();
  await expect(page.getByLabel('Which shop is it?')).not.toHaveValue('');

  const line = page.getByRole('group', { name: 'Add line 1' });
  await line.getByLabel('Name').fill('aubergines');
  await line.getByLabel('In one pack').fill('1');
  await line.getByLabel('Unit').selectOption('kg');
  await line.getByLabel(/Paid for the line/).fill('3,20');
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  await page.screenshot({ path: `test-results/receipt-${test.info().project.name}.png` });
  await page.getByRole('button', { name: 'Put it all away' }).click();
  await expect(page.getByText('Prices kept: aubergines.')).toBeVisible();

  await page.goto('/recipes/ratatouille');
  const plate = page.getByText(/^A plate: €/);
  await expect(plate).toBeVisible();
  await plate.click();
  await expect(page.getByText(/Not counted/).first()).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
});
