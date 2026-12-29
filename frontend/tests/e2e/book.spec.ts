import { readFile } from 'node:fs/promises';

import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { expectToFit } from './fits';
import { invite, join, newHandle } from './people';

test('a family book is filled, kept and printed', async ({ page }) => {
  test.setTimeout(60_000);
  await join(page, invite(), newHandle('book'));
  await page.setViewportSize({ width: 320, height: 800 });
  await page.goto('/recipes/ratatouille');
  await page.getByRole('link', { name: 'Put it in the family book' }).click();
  const pages = page.getByRole('region', { name: 'The pages' });
  await expect(pages.getByText('Ratatouille', { exact: true })).toBeVisible();

  await page.getByLabel('Title of the book').fill('The Sunday table');
  await page.getByLabel('A few words for the first page').fill('For Mina');
  const waiting = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Print the book (PDF)' }).click();
  const file = await waiting;
  expect(file.suggestedFilename()).toBe('family-book.pdf');
  expect((await readFile(await file.path())).subarray(0, 5).toString()).toBe('%PDF-');
  await expect(page.getByText('Your book is in your downloads.')).toBeVisible();

  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await expectToFit(page);
  await page.screenshot({
    path: `test-results/book-${test.info().project.name}.png`,
    fullPage: true,
  });

  await page.goto('/book');
  await expect(page.getByLabel('Title of the book')).toHaveValue('The Sunday table');
  await expect(pages.getByRole('listitem')).toHaveCount(1);
});
