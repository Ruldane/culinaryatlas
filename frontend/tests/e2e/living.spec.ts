import { readFile } from 'node:fs/promises';

import AxeBuilder from '@axe-core/playwright';
import { expect, type Page, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

async function expectAccessible(page: Page) {
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
}

test('two recipes pushed to the basket make one list on paper', async ({ page }) => {
  await page.goto('/recipes/ratatouille');
  await page.getByRole('button', { name: 'More servings' }).click();
  await page.getByRole('button', { name: 'Push to basket' }).click();
  await expect(page.getByText('In your basket, for 7')).toBeVisible();
  await expectAccessible(page);

  await page.goto('/recipes?q=lentil');
  await page.getByRole('button', { name: 'Push Red lentil soup to the basket' }).click();
  await page.getByRole('link', { name: /Basket.*recipes inside: 2/ }).click();

  const produce = page.getByRole('region', { name: 'Fruit and vegetables' });
  await expect(produce.getByText(/aubergine/)).toBeVisible();
  await expectAccessible(page);
  const [download] = await Promise.all([
    page.waitForEvent('download'),
    page.getByRole('button', { name: 'Download the list as a PDF' }).click(),
  ]);
  expect(download.suggestedFilename()).toMatch(/\.pdf$/);
  expect((await readFile(await download.path())).subarray(0, 5).toString()).toBe('%PDF-');
});

test('the welcome table is alive, and never looks at a password', async ({ page }) => {
  await page.goto('/login');
  await expect(page).toHaveURL('/sign-in');
  await page.getByLabel('Email address').fill('ada@example.com');
  await expect(page.locator('[data-served="true"]')).toHaveCount(5);
  await page.getByLabel('Password').click();
  await expect(page.locator('[data-secret="true"]')).toBeAttached();
  await expectAccessible(page);
});

const moving = () =>
  document.getAnimations().filter(({ playState }) => playState === 'running').length;

test('one button calms every page, and the next visit too', async ({ page }) => {
  await page.goto('/recipes/ratatouille');
  await expect.poll(() => page.evaluate(moving)).toBeGreaterThan(0);

  await page.getByRole('button', { name: /Calm the page/ }).click();
  await expect.poll(() => page.evaluate(moving)).toBe(0);
  await page.goto('/');
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  expect(await page.evaluate(moving)).toBe(0);
});

test.describe('with less motion asked by the device', () => {
  test.use({ contextOptions: { reducedMotion: 'reduce' } });

  test('nothing turns or walks', async ({ page }) => {
    await page.goto('/sign-in');
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    await expect.poll(() => page.evaluate(moving)).toBe(0);
  });
});

test('a cooked dish enters the journal, and stamps the passport', async ({ page }) => {
  test.setTimeout(60_000);
  await join(page, invite(), newHandle('traveler'));
  await page.goto('/recipes/ratatouille');
  await page.getByText('I cooked it').click();
  await page.getByLabel('How was it?').selectOption('A triumph');
  await page.getByLabel('What to change next time?').fill('More thyme.');
  await page.getByRole('button', { name: 'Write it down' }).click();
  await expect(page.getByText('Next time: More thyme.')).toBeVisible();

  await page.goto('/kitchen');
  await expectAccessible(page);
  await page.getByRole('link', { name: 'Cooking journal' }).click();
  await expect(page.getByRole('img', { name: '5 of 5' })).toBeVisible();
  await expectAccessible(page);
  await page.goto('/passport');
  await expect(page.getByRole('link', { name: /France/ }).first()).toBeVisible();
  await expectAccessible(page);
});

test('a table for guests, then one plan for two dishes', async ({ page }) => {
  await page.goto('/table');
  await page.getByLabel('meat', { exact: true }).check();
  await page.getByRole('button', { name: 'Find dishes for all' }).click();
  await expect(page.getByRole('button', { name: /to the basket/ }).first()).toBeVisible();
  await expectAccessible(page);

  await page.goto('/timeline?slug=ratatouille&slug=red-lentil-soup');
  await expect(page.getByText(/Start at/)).toBeVisible();
  await expectAccessible(page);
});
