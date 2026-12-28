import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { invite, join, linkFromEmail, newHandle, signIn } from './people';

test('a person joins, writes a profile, and everyone can read it', async ({ page, browser }) => {
  test.slow();
  const handle = newHandle('ada');
  await join(page, invite(), handle);

  await page.getByLabel('About you').fill('Soups first.');
  await page.getByRole('button', { name: 'Save' }).click();
  await expect(page.getByText('Saved.')).toBeVisible();

  const stranger = await browser.newPage();
  await stranger.goto(`/cooks/${handle}`);
  await expect(stranger.getByText('Soups first.')).toBeVisible();
  await expect(stranger.getByText('@example.com')).toHaveCount(0);
  await stranger.close();
});

test('the session survives a reload, ends on sign-out, and hides from scripts', async ({
  page,
}) => {
  test.slow();
  await join(page, invite(), newHandle('grace'));
  await page.reload();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Your account');
  expect(await page.evaluate(() => document.cookie)).toBe('');

  await page.getByRole('button', { name: 'Sign out' }).click();
  await expect(page.getByRole('link', { name: 'Sign in' })).toBeVisible();
  await page.goto('/account');
  await expect(page).toHaveURL('/sign-in');
});

test('a forgotten password is replaced, which signs out the other browser', async ({
  page,
  browser,
}) => {
  test.slow();
  const other = await browser.newPage();
  const email = await join(other, invite(), newHandle('mary'));

  await page.goto('/recover');
  await page.getByLabel('Email address').fill(email);
  await page.getByRole('button', { name: 'Send the link' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Check your inbox');
  const link = await linkFromEmail(page.request, email, 'Choose a new password');
  await page.goto(link);
  await page.getByLabel('New password').fill('a quiet new kitchen');
  await page.getByRole('button', { name: 'Save the new password' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Password changed');

  await signIn(page, email);
  await expect(page.getByRole('alert')).toHaveText('The address or the password is wrong.');
  await signIn(page, email, 'a quiet new kitchen');
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Your account');
  await other.reload();
  await expect(other).toHaveURL('/sign-in');
  await other.close();
});

test('an administrator invites a member, whose link works once', async ({ page, browser }) => {
  test.slow();
  await join(page, invite('administrator'), newHandle('root'));
  await page.goto('/kitchen');
  await page.getByRole('link', { name: 'Invitations' }).click();
  await page.getByRole('button', { name: 'Create a link' }).click();
  const link = (await page.locator('code').textContent()) ?? '';

  const guest = await browser.newPage();
  const handle = newHandle('guest');
  await join(guest, link, handle);
  await guest.goto('/admin/invitations');
  await expect(guest.getByRole('heading', { level: 1 })).toHaveText('Reserved for administrators');
  await guest.close();

  await page.reload();
  await expect(page.getByText(`Used by ${handle}`)).toBeVisible();
});

for (const path of ['/sign-in', '/register', '/register#invitation=x', '/recover']) {
  test(`${path} is accessible and fits a narrow screen`, async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 800 });
    await page.goto(path);
    await expect(page.getByRole('link', { name: 'Sign in' })).toBeVisible();

    const { violations } = await new AxeBuilder({ page }).analyze();
    expect(violations).toEqual([]);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  });
}
