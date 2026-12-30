import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

test('a person keeps a recipe as a favorite and in a collection', async ({ page, browser }) => {
  test.slow();
  await join(page, invite(), newHandle('ada'));
  // Not the first of the list: other journeys publish recipes, then take them back.
  const address = '/recipes/jollof-rice';
  await page.goto(address);
  const title = (await page.getByRole('heading', { level: 1 }).textContent()) ?? '';

  await page.getByRole('button', { name: 'Favorite' }).click();
  await page.getByText('Collections', { exact: true }).click();
  await page.getByLabel('Name of the collection').fill('Sunday lunch');
  await page.getByRole('button', { name: 'Create and add' }).click();
  await expect(page.getByRole('checkbox', { name: 'Sunday lunch' })).toBeChecked();
  await page.reload();
  await expect(page.getByRole('button', { name: 'Favorite' })).toHaveAttribute(
    'aria-pressed',
    'true',
  );

  await page
    .getByRole('navigation', { name: 'Main' })
    .getByRole('link', { name: 'My kitchen' })
    .click();
  await page.getByRole('link', { name: 'Saved recipes' }).click();
  await expect(page.getByRole('region', { name: 'Favorites' })).toContainText(title);
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.getByRole('link', { name: 'Sunday lunch' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Sunday lunch');
  await expect(page.getByRole('link', { name: title })).toBeVisible();

  const stranger = await browser.newPage();
  await stranger.goto(page.url());
  await expect(stranger).toHaveURL('/sign-in');
  await stranger.goto(address);
  await expect(stranger.getByRole('link', { name: 'Sign in to keep this recipe' })).toBeVisible();
  await stranger.close();
});
