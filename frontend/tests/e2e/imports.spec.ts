import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

test('an administrator can only import from the approved source', async ({ page }) => {
  await join(page, invite('administrator'), newHandle('chief'));
  await page.goto('/kitchen');
  await page.getByRole('link', { name: 'Import recipes' }).click();

  await page.getByLabel('Pages, one per line').fill('https://example.org/wiki/Cookbook:Soup');
  await page.getByLabel('Country of these recipes').selectOption('FR');
  await page.getByRole('button', { name: 'Import these pages' }).click();

  await expect(page.getByText('Give up to 50 pages of the Wikibooks Cookbook')).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
});

test('a member cannot open the import page', async ({ page }) => {
  await join(page, invite(), newHandle('ada'));
  await page.goto('/admin/imports');

  await expect(page.getByRole('button', { name: 'Import these pages' })).toBeHidden();
});
