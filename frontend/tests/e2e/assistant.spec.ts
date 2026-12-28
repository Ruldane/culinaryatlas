import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

test('a cook asks, reads the recipes behind the answer, and asks again', async ({ page }) => {
  await join(page, invite(), newHandle('asks'));
  await page.goto('/assistant');
  await page.getByLabel('What would you like to cook?').fill('onion soup');
  await page.getByRole('button', { name: 'Ask', exact: true }).click();

  const first = page.getByRole('region', { name: 'onion soup' });
  await expect(first.getByText('is the closest to what you asked.')).toBeVisible({
    timeout: 20_000,
  });
  await expect(first.getByText('Written by an AI from the recipes shown.')).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);

  // The conversation has an address of its own.
  await page.reload();
  await expect(first.getByText('is the closest to what you asked.')).toBeVisible();
  await page.getByLabel('Ask something else').fill('the same, without milk');
  await page.getByRole('button', { name: 'Ask', exact: true }).click();
  const second = page.getByRole('region', { name: 'the same, without milk' });
  await expect(second.getByText('Left out: milk.')).toBeVisible({ timeout: 20_000 });
  await second.getByRole('listitem').getByRole('link').first().click();
  await expect(page).toHaveURL(/\/recipes\//);
});

test('a cook adapts a recipe, and the original does not change', async ({ page }) => {
  await join(page, invite(), newHandle('adapts'));
  await page.goto('/recipes/potato-tortilla');
  await page.getByRole('link', { name: 'Adapt this recipe' }).click();
  await page.getByLabel('What should change?').fill('without eggs');
  await page.getByLabel('For how many people').selectOption('3');
  await page.getByLabel('Cook it with').selectOption('Air fryer');
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.getByRole('button', { name: 'Adapt this recipe' }).click();

  const recipe = page.getByRole('article');
  await expect(recipe.getByText('Nobody has tested it in a kitchen.')).toBeVisible({
    timeout: 20_000,
  });
  await expect(recipe.getByRole('link', { name: 'Potato tortilla' })).toBeVisible();
  await expect(page.getByText('Machines differ.')).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);

  await recipe.getByRole('button', { name: 'Save in my studio' }).click();
  await recipe.getByRole('link', { name: 'Open the draft' }).click();
  await expect(page.getByLabel('Name of the dish')).toHaveValue('Potato tortilla, adapted');
  await page.goto('/recipes/potato-tortilla');
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Potato tortilla');
});

test('a visitor signs in before asking', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('link', { name: 'Or ask in your own words' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Sign in');
});
