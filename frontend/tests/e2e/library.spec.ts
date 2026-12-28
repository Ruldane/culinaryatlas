import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

test('a person keeps a recipe as a favorite and in a collection', async ({ page, browser }) => {
  test.slow();
  await join(page, invite(), newHandle('ada'));
  await page.goto('/recipes');
  const first = page.getByRole('main').getByRole('listitem').getByRole('link').first();
  const title = (await first.textContent()) ?? '';
  await first.click();
  const address = page.url();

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

  await page.getByRole('navigation').getByRole('link', { name: 'My kitchen' }).click();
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
