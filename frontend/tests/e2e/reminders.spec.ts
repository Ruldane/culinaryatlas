import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

test('the chicken leaves the freezer the evening before', async ({ page }) => {
  test.setTimeout(60_000);
  await join(page, invite(), newHandle('early'));
  await page.goto('/pantry');
  await page.getByLabel('What is it?').fill('Chicken thighs');
  await page.getByLabel('Where?').selectOption('Freezer');
  await page.getByRole('button', { name: 'Add', exact: true }).click();
  await expect(page.getByText('In the freezer')).toBeVisible();

  await page.goto('/recipes/oyakodon');
  await page.getByText('Plan this recipe').click();
  const tomorrow = await page.evaluate(() => {
    const day = new Date();
    day.setDate(day.getDate() + 1);
    const two = (part: number) => String(part).padStart(2, '0');
    return `${String(day.getFullYear())}-${two(day.getMonth() + 1)}-${two(day.getDate())}`;
  });
  await page.getByLabel('Day', { exact: true }).fill(tomorrow);
  await page.getByRole('button', { name: 'Add to my meals' }).click();
  await expect(page.getByRole('link', { name: 'See the week' })).toBeVisible();

  await page.setViewportSize({ width: 320, height: 800 });
  await page.goto('/reminders');
  const tonight = page.getByRole('region', { name: 'Tonight' });
  await expect(tonight.getByText('Take out of the freezer')).toBeVisible();
  await expect(tonight.getByText('Chicken thighs')).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  await page.screenshot({ path: `test-results/reminders-${test.info().project.name}.png` });

  const waiting = page.waitForEvent('download');
  await page.getByRole('link', { name: 'Put them in my calendar' }).click();
  expect((await waiting).suggestedFilename()).toBe('reminders.ics');
});
