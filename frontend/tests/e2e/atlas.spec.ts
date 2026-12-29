import { expect, test } from '@playwright/test';

test('from the map to a recipe', async ({ page, isMobile }) => {
  await page.goto('/atlas');
  const brazil = page.locator('svg [data-code="BR"]');

  if (!isMobile) {
    await brazil.hover();
    await expect(page.getByText('Brazil', { exact: true }).first()).toBeVisible();
  }
  await brazil.click();

  await expect(page).toHaveURL('/atlas/BR');
  await page
    .getByRole('region', { name: 'Recipes' })
    .getByRole('link', { name: 'Moqueca baiana' })
    .click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Moqueca baiana');
});

test('the list gives the same way without the map, from the keyboard', async ({ page }) => {
  await page.goto('/atlas');

  await page.getByRole('main').getByRole('link', { name: 'Japan' }).press('Enter');

  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Japan');
});

test('a search combines words, a country and an ingredient', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('searchbox').fill('rice');
  await page.getByRole('button', { name: 'Search' }).click();
  await expect(page.getByRole('link', { name: 'Jollof rice' })).toBeVisible();
  await expect(page.getByRole('link', { name: 'Oyakodon' })).toBeVisible();

  // A small screen keeps the filters behind a button.
  const filters = page.getByRole('button', { name: /^Filters/ });
  if (await filters.isVisible()) await filters.click();
  await page.getByLabel('Country').selectOption({ label: 'Japan' });

  await expect(page).toHaveURL('/recipes?query=rice&country=JP');
  await expect(page.getByRole('link', { name: 'Jollof rice' })).toBeHidden();
  await expect(page.getByRole('link', { name: 'Oyakodon' })).toBeVisible();
  await page.goBack();
  await expect(page.getByRole('link', { name: 'Jollof rice' })).toBeVisible();
});
