import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { expectToFit } from './fits';
import { invite, join, newHandle } from './people';

/** Pages that only hold doors: they have no help. */
const DOORS = ['/', '/wonders', '/kitchen'];

test('the kitchen becomes a list, and a tool explains itself', async ({ page, isMobile }) => {
  await join(page, invite(), newHandle('kim'));
  await page.goto('/kitchen');
  await page.getByRole('button', { name: 'List', exact: true }).click();
  await page.reload();
  await expect(page.getByRole('button', { name: 'List', exact: true })).toHaveAttribute(
    'aria-pressed',
    'true',
  );
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);

  await page
    .getByRole('region', { name: 'Plan the week' })
    .getByRole('link', { name: 'Nothing wasted' })
    .click();
  const help = page.getByRole('button', { name: 'How it works', exact: true });
  const result = page.getByText(/Nothing enters your week before you say yes/);
  // A wide screen explains the tool at once. A phone shows the tool, and explains when asked.
  if (isMobile) await help.click();
  await expect(result).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.keyboard.press('Escape');
  await expect(result).toBeHidden();
  await help.focus();
  await page.keyboard.press('Enter');
  await expect(result).toBeVisible();
});

test('the kitchen and its help fit a phone', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 700 });
  await join(page, invite(), newHandle('kim'));
  for (const path of [
    '/',
    '/wonders',
    '/kitchen',
    '/waste',
    '/ghost',
    '/table',
    '/studio',
    '/messages',
  ]) {
    await page.goto(path);
    if (!DOORS.includes(path))
      await page.getByRole('button', { name: 'How it works', exact: true }).click();
    await expectToFit(page);
  }
});

test('the menu leads anyone to the ten wonders', async ({ page, isMobile }) => {
  await page.goto('/');
  await page
    .getByRole('navigation', { name: 'Main' })
    .getByRole('link', { name: 'Wonders' })
    .click();
  const wonders = page.getByRole('region', { name: 'Little wonders' });
  await expect(wonders.getByRole('link')).toHaveCount(10);
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.screenshot({
    path: `test-results/wonders-${test.info().project.name}.png`,
    fullPage: true,
  });
  await wonders.getByRole('button', { name: 'How it works: The capsule' }).click();
  await expect(page.getByText(/^It keeps words, a voice and a dish/)).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.screenshot({ path: `test-results/wonders-help-${test.info().project.name}.png` });
  await page.keyboard.press('Escape');

  await page.getByRole('button', { name: 'List', exact: true }).click();
  await wonders.getByRole('button', { name: 'How it works: The time machine' }).click();
  await page.screenshot({ path: `test-results/wonders-list-${test.info().project.name}.png` });
  await page.keyboard.press('Escape');

  // The page of a wonder explains itself until the person has understood.
  await wonders.getByRole('link', { name: 'The weather on the plate' }).click();
  await expect(page.getByRole('radio', { name: 'Snow' })).toBeVisible();
  if (isMobile) await page.getByRole('button', { name: 'How it works', exact: true }).click();
  await expect(page.getByText(/^It finds the countries where this month/)).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.screenshot({ path: `test-results/wonders-first-${test.info().project.name}.png` });
  await page.getByRole('button', { name: 'Got it' }).click();
  await page.reload();
  await expect(page.getByRole('radio', { name: 'Snow' })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Got it' })).toBeHidden();
});

test('the help of a door hides nothing of the door, and stays under the mouse', async ({
  page,
  isMobile,
}) => {
  await page.goto('/wonders');
  for (const view of ['Pictures', 'List']) {
    await page.getByRole('button', { name: view, exact: true }).click();
    const door = page.getByRole('listitem').filter({ hasText: 'The weather on the plate' });
    const button = door.getByRole('button', { name: /^How it works/ });
    const does = page.getByText(/^It finds the countries where this month/);
    await (isMobile ? button.click() : button.hover());
    await expect(does).toBeVisible();

    const [outside, panel] = [await door.boundingBox(), await door.locator('dl').boundingBox()];
    if (!outside || !panel) throw new Error('The door or its help is not on the page.');
    expect(panel.y).toBeGreaterThanOrEqual(outside.y + outside.height - 1);
    expect(panel.width).toBeLessThanOrEqual(26 * 16);

    if (!isMobile) {
      // Slowly down from the button to the words: the help must not close on the way.
      const from = await button.boundingBox();
      if (!from) throw new Error('The button is not on the page.');
      const x = from.x + from.width / 2;
      for (let y = from.y + from.height / 2; y < panel.y + 20; y += 4) await page.mouse.move(x, y);
      await expect(does).toBeVisible();
    }
    await page.keyboard.press('Escape');
    await expect(does).toBeHidden();
    await page.mouse.move(0, 0);
  }
});

test('a chosen dish and its form fit a phone', async ({ page }) => {
  await join(page, invite(), newHandle('chosen'));
  await page.setViewportSize({ width: 320, height: 800 });
  for (const path of ['/capsules', '/postcards', '/duels', '/dinners', '/batch']) {
    await page.goto(`${path}?recipe=ratatouille`);
    await expect(page.getByRole('button', { name: 'Another dish' }).first(), path).toBeVisible();
    await expectToFit(page);
  }
});
