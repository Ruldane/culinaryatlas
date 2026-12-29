import AxeBuilder from '@axe-core/playwright';
import { expect, type Page, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

// A microphone that plays a tone, and gives its permission alone.
test.use({
  launchOptions: async ({ browserName }, use) => {
    const fake = ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'];
    await use({ args: browserName === 'chromium' ? fake : [] });
  },
});

async function expectAccessible(page: Page) {
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
}

async function picture(page: Page, name: string) {
  await page.waitForTimeout(1500);
  const path = `test-results/${name}-${test.info().project.name}.png`;
  await page.screenshot({ path, fullPage: true });
}

test('a kitchen becomes a restaurant, and a friend books', async ({ page, browser }) => {
  test.setTimeout(60_000);
  await join(page, invite(), newHandle('chef'));
  await page.goto('/restaurant');
  await page.getByLabel('Name of the restaurant').fill('Chez Ada');
  for (const [words, dish] of [
    ['ratatouille', /Ratatouille/],
    ['cacio', /Cacio e pepe/],
  ] as const) {
    await page.getByLabel('Add a dish to the menu').fill(words);
    await page
      .getByRole('list', { name: 'Dishes found' })
      .getByRole('button', { name: dish })
      .click();
  }
  await page.getByRole('radio', { name: 'Songs' }).check();
  await expectAccessible(page);
  await picture(page, 'restaurant');
  await page.getByRole('button', { name: 'Open the restaurant' }).click();
  const link = await page.getByText(/\/table-for-you#token=/).textContent();

  const far = await browser.newContext();
  const friend = await far.newPage();
  await friend.goto(link ?? '');
  await friend.getByLabel('Your first name').fill('Rose');
  await friend.getByLabel('How many are you?').fill('2');
  await friend.getByLabel('What must not be on the plate?').fill('Peanuts');
  await expectAccessible(friend);
  await picture(friend, 'menu');
  await friend.getByRole('button', { name: 'Book the table' }).click();
  await expect(friend.getByText(/Your table is booked/)).toBeVisible();
  await far.close();

  await page.reload();
  const mine = page.getByRole('article', { name: 'Chez Ada' });
  await expect(mine.getByText('Avoids: Peanuts')).toBeVisible();
  await expectAccessible(page);
  for (const [button, name] of [
    ['Print the menu', 'menu'],
    ['Print the bills', 'bills'],
  ] as const) {
    const download = page.waitForEvent('download');
    await mine.getByRole('button', { name: button }).click();
    await (await download).saveAs(`test-results/${name}-${test.info().project.name}.pdf`);
  }
  await page.goto('/news');
  await expect(page.getByText('Someone booked a table in your restaurant.')).toBeVisible();
});

test('a ghost whispers, and says its name at the end', async ({ page }) => {
  test.setTimeout(60_000);
  await join(page, invite(), newHandle('hunter'));
  await page.goto('/ghost');
  await page.getByRole('button', { name: 'Call a ghost' }).click();
  const clues = page.getByRole('list', { name: 'What the ghost says' }).getByRole('listitem');
  await expect(clues).toHaveCount(1);
  await page.getByRole('button', { name: /^One more clue/ }).click();
  await expect(clues).toHaveCount(2);
  await page.getByLabel('What is its name?').fill('A shoe');
  await page.getByRole('button', { name: 'Say the name' }).click();
  await expect(page.getByText(/The ghost does not move/)).toBeVisible();
  // The clues fade in: their colors are measured once they are there.
  await picture(page, 'ghost');
  await expectAccessible(page);
  await page.getByRole('button', { name: 'Give up' }).click();
  await page.getByRole('button', { name: 'Give up' }).click();
  await expect(page.getByRole('heading', { name: /^It was: / })).toBeVisible();
  await expect(page.getByText('Named: 0. Escaped: 1.')).toBeVisible();
  await expectAccessible(page);
});

test('words and a voice wait for their day', async ({ page, browser, browserName }) => {
  test.skip(browserName !== 'chromium', 'Only Chromium has a microphone for tests.');
  test.setTimeout(60_000);
  await join(page, invite(), newHandle('elder'));
  await page.goto('/capsules?recipe=ratatouille');
  await page.getByLabel('For whom? A first name').fill('Rose');
  await page.getByLabel('Your words for that day').fill('Add the lemon at the very end.');
  await page.getByRole('button', { name: 'Record your voice' }).click();
  await expect(page.getByText('0:01 of 2:00')).toBeVisible();
  await page.getByRole('button', { name: 'Stop' }).click();
  const voice = page.getByLabel('Your recording');
  // The browser really plays it, under the security rules of the site.
  await expect
    .poll(() => voice.evaluate((player: HTMLAudioElement) => player.readyState))
    .toBeGreaterThan(0);
  await expectAccessible(page);
  await picture(page, 'capsule');
  const kept = page.waitForResponse((answer) => answer.url().endsWith('/voice'));
  await page.getByRole('button', { name: 'Close the capsule' }).click();
  expect((await kept).status()).toBe(200);
  const link = await page.getByText(/\/capsule#token=/).textContent();

  const far = await browser.newContext();
  const child = await far.newPage();
  const answer = child.waitForResponse((seen) => seen.url().endsWith('/capsules/held'));
  await child.goto(link ?? '');
  await expect(child.getByText(/^Days left: 36\d$/)).toBeVisible();
  await expect(child.getByText('There is a voice inside.')).toBeVisible();
  expect(await (await answer).text()).not.toContain('lemon');
  await expectAccessible(child);
  await picture(child, 'capsule-closed');
  await far.close();

  // Its author waits too, but can throw it away.
  await page.reload();
  const jar = page.getByRole('article', { name: 'For Rose' });
  await expect(jar.getByText(/^Opens on /)).toBeVisible();
  await expect(jar.getByText('lemon')).toBeHidden();
  await jar.getByRole('button', { name: 'Delete this capsule' }).click();
  await jar.getByRole('button', { name: 'Delete this capsule' }).click();
  await expect(jar).toBeHidden();
});
