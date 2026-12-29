import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

/** Pages that only hold doors: they have no help. */
const DOORS = ['/', '/wonders', '/kitchen'];

test('the kitchen becomes a list, and a tool explains itself', async ({ page }) => {
  await join(page, invite(), newHandle('kim'));
  await page.goto('/kitchen');
  await page.getByRole('button', { name: 'List' }).click();
  await page.reload();
  await expect(page.getByRole('button', { name: 'List' })).toHaveAttribute('aria-pressed', 'true');
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);

  await page
    .getByRole('region', { name: 'At home' })
    .getByRole('link', { name: 'Nothing wasted' })
    .click();
  const help = page.getByRole('button', { name: 'How it works' });
  await help.focus();
  await page.keyboard.press('Enter');
  const result = page.getByText(/Nothing enters your week before you say yes/);
  await expect(result).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.keyboard.press('Escape');
  await expect(result).toBeHidden();
});

test('the kitchen and its help fit a phone', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 700 });
  await join(page, invite(), newHandle('kim'));
  for (const path of ['/', '/wonders', '/kitchen', '/waste', '/table', '/studio', '/messages']) {
    await page.goto(path);
    if (!DOORS.includes(path)) await page.getByRole('button', { name: 'How it works' }).click();
    const wide = await page.evaluate(() => {
      const { scrollWidth, clientWidth } = document.documentElement;
      return scrollWidth - clientWidth;
    });
    expect(wide, path).toBeLessThanOrEqual(0);
  }
});

test('the menu leads anyone to the ten wonders', async ({ page }) => {
  await page.goto('/');
  await page
    .getByRole('navigation', { name: 'Main' })
    .getByRole('link', { name: 'Wonders' })
    .click();
  const wonders = page.getByRole('region', { name: 'Little wonders' });
  await expect(wonders.getByRole('link')).toHaveCount(10);
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.screenshot({
    path: `test-results/wonders-${test.info().project.name}.png`,
    fullPage: true,
  });
  await wonders.getByRole('link', { name: 'The weather on the plate' }).click();
  await expect(page.getByRole('radio', { name: 'Snow' })).toBeVisible();
});
