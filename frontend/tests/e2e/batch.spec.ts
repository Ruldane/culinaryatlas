import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { expectToFit } from './fits';
import { invite, join, newHandle } from './people';

test('one pot is spread over the week, with its shopping and its freezer', async ({ page }) => {
  test.setTimeout(60_000);
  await join(page, invite(), newHandle('batch'));
  await page.setViewportSize({ width: 320, height: 800 });
  await page.goto('/batch?recipe=ratatouille');
  await expect(page.getByText('Ratatouille', { exact: true })).toBeVisible();
  await page.getByLabel('People at each meal').fill('2');
  await page.getByRole('button', { name: 'Show me the week' }).click();

  await expect(page.getByRole('link', { name: 'Ratatouille, for 8' })).toBeVisible();
  await expect(page.getByText('In the fridge', { exact: true })).toHaveCount(1);
  await expect(page.getByText('In the freezer the same day')).toHaveCount(2);
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await expectToFit(page);
  await page.screenshot({
    path: `test-results/batch-${test.info().project.name}.png`,
    fullPage: true,
  });

  await page.getByRole('button', { name: 'Put it in my week' }).click();
  await page.getByRole('link', { name: 'See the week' }).click();
  await expect(page.getByText(/^Cook for 8/)).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);

  // One list buys for the eight portions, and the evening before speaks of the box.
  await page.getByRole('button', { name: 'Make the shopping list' }).click();
  await expect(page.getByRole('checkbox').first()).toBeVisible();
});
