import { expect, type Page } from '@playwright/test';

/** Write a short recipe and publish it. Return its address. */
export async function publish(cook: Page, administrator: Page, dish: string): Promise<string> {
  await cook.goto('/studio');
  await cook.getByRole('button', { name: 'Write a recipe' }).click();
  await cook.getByLabel('Name of the dish').fill(dish);
  await cook.getByLabel('In a few words').fill('A pot for two evenings.');
  await cook.getByLabel('Serves').fill('4');
  await cook.getByLabel('Add a country').selectOption('France');
  await cook.getByLabel('Quantity').fill('300');
  await cook.getByLabel('Unit').selectOption('g');
  await cook.getByLabel('Ingredient', { exact: true }).fill('green lentils');
  await cook.getByLabel('What to do').fill('Simmer until soft.');
  await cook.getByLabel(/I wrote this text/).check();
  await cook.getByRole('button', { name: 'Send for approval' }).click();
  await expect(cook.getByRole('heading', { level: 1 })).toHaveText('In good hands');

  await administrator.goto('/admin/reviews');
  await administrator.getByRole('link', { name: dish }).click();
  await administrator.getByRole('button', { name: 'Approve and publish' }).click();
  // Then comes the next recipe that waits, or the list when there is none.
  await expect(administrator.getByRole('heading', { level: 1 })).not.toHaveText(dish);

  await cook.goto(`/recipes?q=${encodeURIComponent(dish)}`);
  await cook.getByRole('link', { name: dish }).first().click();
  await expect(cook.getByRole('heading', { level: 1 })).toHaveText(dish);
  return new URL(cook.url()).pathname;
}

/** Remove it again: the tests share one atlas. */
export async function unpublish(cook: Page, dish: string) {
  await cook.goto('/studio');
  await cook.getByRole('link', { name: dish }).click();
  await cook.getByRole('button', { name: 'Delete this recipe' }).click();
  await cook.getByRole('button', { name: 'Delete for good' }).click();
  await expect(cook.getByText('Nothing here yet.')).toBeVisible();
}
