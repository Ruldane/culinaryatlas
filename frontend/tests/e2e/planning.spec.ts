import AxeBuilder from '@axe-core/playwright';
import { expect, type Page, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

async function expectAccessible(page: Page) {
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
}

async function addToPantry(page: Page, name: string, quantity = '', unit = '') {
  await page.getByLabel('What is it?').fill(name);
  await page.getByLabel('How much?').fill(quantity);
  await page.getByLabel('Unit').selectOption(unit);
  await page.getByRole('button', { name: 'Add', exact: true }).click();
  await expect(page.getByLabel('What is it?')).toHaveValue('');
}

test('from the pantry to a meal, to the shopping list, and back to the pantry', async ({
  page,
}) => {
  test.setTimeout(90_000);
  await join(page, invite(), newHandle('home'));
  await page.goto('/kitchen');
  await page.getByRole('link', { name: 'Pantry', exact: true }).click();
  await addToPantry(page, 'Potatoes', '5', 'kg');
  await addToPantry(page, 'Olive oil');
  await expectAccessible(page);

  const meals = page.getByRole('region', { name: 'What you can cook with it' });
  await meals.getByRole('link', { name: 'Potato tortilla' }).click();
  await page.getByText('Plan this recipe').click();
  await page.getByLabel('For how many').fill('8');
  await page.getByRole('button', { name: 'Add to my meals' }).click();
  await page.getByRole('link', { name: 'See the week' }).click();
  await expect(page.getByRole('link', { name: 'Potato tortilla' })).toBeVisible();
  await expect(page.getByText('Serves 8')).toBeVisible();
  await expectAccessible(page);

  await page.getByRole('button', { name: 'Make the shopping list' }).click();
  const toBuy = page.getByRole('region', { name: 'To buy' });
  const eggs = toBuy.getByRole('checkbox', { name: /egg/ });
  await expect(eggs).toBeVisible();
  const toCheck = page.getByRole('region', { name: 'Check at home first' });
  await expect(toCheck.getByText(/potato/i).first()).toBeVisible();
  await expectAccessible(page);
  await eggs.click();
  await expect(eggs).toBeChecked();
  await page.reload();
  await expect(eggs).toBeChecked();
  await page.getByRole('button', { name: 'Put what I bought in my pantry' }).click();
  await expect(eggs).toHaveCount(0);

  await page.goto('/pantry');
  await expect(page.getByRole('button', { name: /Take out .*egg/i })).toBeVisible();
});

test('suggestions follow what a person keeps, once agreed', async ({ page }) => {
  await join(page, invite(), newHandle('curious'));
  await page.goto('/recipes/potato-tortilla');
  await page.getByRole('button', { name: 'Favorite' }).click();
  await page.goto('/discover');
  await expect(page.getByText('New in the atlas').first()).toBeVisible();
  await expect(page.getByText(/like Potato tortilla/)).toHaveCount(0);

  await page.getByRole('checkbox', { name: /Choose recipes from what I keep/ }).click();

  await expect(page.getByText(/like Potato tortilla/).first()).toBeVisible();
  await expectAccessible(page);
});
