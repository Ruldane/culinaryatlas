import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

test('a visitor finds what to cook with eggs', async ({ page }) => {
  await page.goto('/match');
  await page.getByLabel('What do you have?').fill('eggs, potatoes, onions');
  await page.getByRole('button', { name: 'Find recipes' }).click();

  const results = page.getByRole('region', { name: 'Recipes for what you have' });
  await expect(results.getByRole('link', { name: 'Potato tortilla' })).toBeVisible();
  await expect(results.getByText('You have everything.').first()).toBeVisible();
  // The address holds the question.
  await page.reload();
  await expect(results.getByRole('link', { name: 'Potato tortilla' })).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
});

test('what a person leaves out disappears from the suggestions', async ({ page }) => {
  await join(page, invite(), newHandle('taste'));
  await page.goto('/kitchen');
  await page.getByRole('link', { name: 'Tastes and allergies' }).click();
  await page.getByRole('checkbox', { name: 'eggs' }).check();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.getByRole('button', { name: 'Save' }).click();
  await expect(page.getByText('Saved.')).toBeVisible();
  await page.reload();
  await expect(page.getByRole('checkbox', { name: 'eggs' })).toBeChecked();

  await page.goto('/match?have=eggs&have=potatoes&have=onions');
  await expect(page.getByText('Left out: eggs.')).toBeVisible();
  await expect(page.getByRole('link', { name: 'Potato tortilla' })).toHaveCount(0);

  await page.goto('/recipes/potato-tortilla');
  await expect(page.getByText('You leave out eggs, and this recipe has it.')).toBeVisible();
});
