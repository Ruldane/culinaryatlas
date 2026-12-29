import { createHmac } from 'node:crypto';
import { readFile } from 'node:fs/promises';

import AxeBuilder from '@axe-core/playwright';
import { expect, type Page, test } from '@playwright/test';

import { invite, join, newHandle, PASSWORD, signIn } from './people';

/** What an authenticator application shows. A later period gives a code that was never used. */
function codeOf(secret: string, later = 0) {
  const bits = Array.from(secret)
    .map((letter) =>
      'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'.indexOf(letter).toString(2).padStart(5, '0'),
    )
    .join('');
  const key = Buffer.from((bits.match(/.{8}/g) ?? []).map((byte) => parseInt(byte, 2)));
  const step = Buffer.alloc(8);
  step.writeBigUInt64BE(BigInt(Math.floor(Date.now() / 30_000) + later));
  const digest = createHmac('sha1', key).update(step).digest();
  const number = digest.readUInt32BE((digest.at(-1) ?? 0) & 15) & 0x7fffffff;
  return String(number % 1_000_000).padStart(6, '0');
}

async function expectAccessible(page: Page) {
  const { violations } = await new AxeBuilder({ page }).analyze();
  expect(violations).toEqual([]);
}

test('a second proof protects the account, and a recovery code replaces the phone', async ({
  page,
}) => {
  test.slow();
  const email = await join(page, invite(), newHandle('ada'));
  await page.getByRole('link', { name: 'Second proof at sign-in' }).click();
  await page.getByLabel('Password').fill(PASSWORD);
  await page.getByRole('button', { name: 'Set it up' }).click();
  await expect(page.getByRole('img', { name: /QR code/ })).toBeVisible();
  await expectAccessible(page);
  const secret = (await page.locator('code').textContent()) ?? '';
  await page.getByLabel('Code', { exact: true }).fill(codeOf(secret));
  await page.getByRole('button', { name: 'Turn it on' }).click();
  await expect(page.getByRole('listitem').locator('code')).toHaveCount(10);
  const recovery = (await page.locator('code').first().textContent()) ?? '';
  await expectAccessible(page);
  await page.getByRole('button', { name: 'I have kept them' }).click();

  for (const code of [codeOf(secret, 1), recovery]) {
    await page.goto('/account');
    await page.getByRole('button', { name: 'Sign out' }).click();
    await signIn(page, email);
    await page.getByLabel('Code', { exact: true }).fill(code);
    await page.getByRole('button', { name: 'Sign in' }).click();
    await expect(page.getByRole('heading', { level: 1 })).toHaveText('Your account');
  }
});

test('a person takes a copy of their data, then closes the account', async ({ page }, testInfo) => {
  test.slow();
  const handle = newHandle('grace');
  const email = await join(page, invite(), handle);
  await page.getByRole('link', { name: 'My data, and closing my account' }).click();
  await expectAccessible(page);

  const waiting = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Download my data' }).click();
  const file = await waiting;
  expect(file.suggestedFilename()).toBe('culinary-atlas.json');
  const copy = testInfo.outputPath('copy.json');
  await file.saveAs(copy);
  const data = JSON.parse(await readFile(copy, 'utf8')) as {
    account: { email: string }[];
  };
  expect(data.account[0]?.email).toBe(email);

  await page.getByText('Close my account').click();
  await page.getByLabel('Password').fill(PASSWORD);
  await page.getByRole('button', { name: 'Delete everything' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Your account is closed');
  await page.goto(`/cooks/${handle}`);
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Nobody by that name');
  await signIn(page, email);
  await expect(page.getByRole('alert')).toHaveText('The address or the password is wrong.');
});

test('an administrator sees the state of the site', async ({ page }) => {
  test.slow();
  await join(page, invite('administrator'), newHandle('root'));
  await page.goto('/kitchen');
  await page.getByRole('link', { name: 'State of the site' }).click();
  await expect(page.getByRole('heading', { name: 'Background work' })).toBeVisible();
  await expect(page.getByText('Published recipes')).toBeVisible();
  await expectAccessible(page);
});
