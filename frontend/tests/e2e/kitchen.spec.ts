import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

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
  for (const path of ['/kitchen', '/waste', '/table', '/studio', '/messages']) {
    await page.goto(path);
    if (path !== '/kitchen') await page.getByRole('button', { name: 'How it works' }).click();
    const wide = await page.evaluate(() => {
      const { scrollWidth, clientWidth } = document.documentElement;
      return scrollWidth - clientWidth;
    });
    expect(wide, path).toBeLessThanOrEqual(0);
  }
});
