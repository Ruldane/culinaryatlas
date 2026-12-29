import AxeBuilder from '@axe-core/playwright';
import { expect, type Page, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

async function expectAccessible(page: Page) {
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
}

test('two people share a kitchen, and vote for dinner', async ({ page, browser }) => {
  test.setTimeout(90_000);
  await join(page, invite(), newHandle('host'));
  const other = await browser.newContext();
  const phone = await other.newPage();
  await phone.setViewportSize({ width: 320, height: 800 });
  await join(phone, invite(), newHandle('mate'));

  await page.goto('/our-home');
  await expect(page.getByRole('region', { name: 'Yours alone, always' })).toBeVisible();
  await expectAccessible(page);
  await page.getByLabel('Name on the door').fill('Rue des Lilas');
  await page.getByRole('button', { name: 'Start our home' }).click();
  await page.getByRole('button', { name: 'Invite someone' }).click();
  const link = (await page.getByText(/\/join#token=/).textContent()) ?? '';
  await expectAccessible(page);

  await phone.goto(link);
  await expect(phone.getByText(/lives here\./)).toBeVisible();
  await expectAccessible(phone);
  expect(await phone.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  await phone.getByRole('button', { name: 'Come in' }).click();
  await expect(phone.getByRole('heading', { level: 1 })).toHaveText('Rue des Lilas');
  await expect(phone.getByRole('list').getByText(/, you/)).toBeVisible();

  // One writes the milk, the other ticks it.
  await page.goto('/shopping');
  await page.getByLabel('Name of the list').fill('Friday');
  await page.getByRole('button', { name: 'Start a list' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Friday');
  await page.getByLabel('What to buy').fill('milk');
  await page.getByRole('button', { name: 'Add to the list' }).click();
  await expect(page.getByRole('checkbox', { name: /milk/ })).toBeVisible();
  await phone.goto('/shopping');
  await phone.getByRole('link', { name: 'Friday' }).click();
  await phone.getByRole('checkbox', { name: /milk/ }).click();
  await expect(phone.getByRole('checkbox', { name: /milk/ })).toBeChecked();
  await page.reload();
  await expect(page.getByRole('checkbox', { name: /milk/ })).toBeChecked();

  // The site chooses three dishes, and the last voice ends the vote. The recipe of another
  // test can be among them and disappear with its author: the two vote for a dish that stays.
  const lasting = (at: Page) =>
    at
      .getByRole('button', { name: /^I want/ })
      .filter({ hasNotText: '_' })
      .first();
  await page.goto('/vote');
  await page.getByRole('button', { name: 'Ask everyone' }).click();
  await lasting(page).click();
  await expect(page.getByText(/1 of 2 have voted/)).toBeVisible();
  await expectAccessible(page);
  await phone.goto('/news');
  await phone.getByRole('link', { name: /what do we eat/ }).click();
  await lasting(phone).click();
  await expect(phone.getByText(/^We eat: /)).toBeVisible();
  await expectAccessible(phone);
  expect(await phone.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  await phone.screenshot({ path: `test-results/vote-${test.info().project.name}.png` });
  await phone.getByRole('button', { name: 'Put it on the plan' }).click();
  await expect(phone.getByRole('link', { name: 'See the week' })).toBeVisible();

  await other.close();
});
