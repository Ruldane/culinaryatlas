import AxeBuilder from '@axe-core/playwright';
import { expect, type Page, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

async function expectAccessible(page: Page) {
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
}

test('two distant kitchens cook one dish and sit down together', async ({ page, browser }) => {
  test.setTimeout(60_000);
  await join(page, invite(), newHandle('host'));
  await page.goto('/recipes/ratatouille');
  await page.getByRole('link', { name: 'Cook it with someone far away' }).click();
  await page.getByRole('button', { name: 'Set the two tables' }).click();
  const link = await page.getByText(/\/together#token=/).textContent();
  await expectAccessible(page);
  await page.getByRole('link', { name: 'Go to our table' }).click();
  await expect(page.getByText('not here yet')).toBeVisible();

  // Another device, without an account.
  const far = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const guest = await far.newPage();
  await guest.goto(link ?? '');
  await guest.getByLabel('Your first name').fill('Rose');
  await expectAccessible(guest);
  await guest.getByRole('button', { name: 'Come to the table' }).click();
  await guest.getByRole('button', { name: 'Step 1: done' }).click();
  await guest.getByRole('button', { name: 'I am at the table' }).click();

  await expect(page.getByText('Already done by Rose')).toBeVisible({ timeout: 10_000 });
  await page.getByRole('button', { name: 'I am at the table' }).click();
  await expect(page.getByText(/You are both at the table/)).toBeVisible();
  await expectAccessible(page);
  await expect(guest.getByText(/You are both at the table/)).toBeVisible({ timeout: 10_000 });
  await expectAccessible(guest);
  await page.screenshot({ path: 'test-results/dinner-host.png', fullPage: true });
  await guest.screenshot({ path: 'test-results/dinner-guest.png', fullPage: true });
  await far.close();
});

test('a dish travels as a postcard and opens without an account', async ({ page, browser }) => {
  test.setTimeout(60_000);
  await join(page, invite(), newHandle('sender'));
  await page.goto('/postcards?recipe=ratatouille');
  await page.getByLabel('For whom? A first name').fill('Rose');
  await page
    .getByLabel('Your words')
    .fill('The market smells of thyme. Cook this and think of us.');
  await expectAccessible(page);
  await page.getByRole('button', { name: 'Seal the card' }).click();
  const link = await page.getByText(/\/card#token=/).textContent();

  const far = await browser.newContext();
  const friend = await far.newPage();
  await friend.goto(link ?? '');
  await expectAccessible(friend);
  await friend.getByRole('button', { name: 'Open the card' }).click();
  await expect(friend.getByText(/smells of thyme/)).toBeVisible();
  await expectAccessible(friend);
  // The card turns over once: the picture waits for the end.
  await friend.waitForTimeout(1300);
  await friend.screenshot({ path: 'test-results/card.png' });
  await friend.getByRole('link', { name: 'Cook this dish' }).click();
  await expect(friend.getByRole('heading', { level: 1 })).toHaveText('Ratatouille');
  await far.close();

  await page.reload();
  await expect(page.getByText(/opened on/)).toBeVisible();
  await page.goto('/news');
  await expect(page.getByText('Your postcard was opened: Ratatouille.')).toBeVisible();
});

test('the time machine takes the tomatoes out of France', async ({ page }) => {
  await page.goto('/time?country=FR&year=1900');
  await expect(page.getByRole('heading', { name: 'France in 1900' })).toBeVisible();
  await expectAccessible(page);

  const year = page.getByRole('slider', { name: 'Year' });
  await year.focus();
  await page.keyboard.press('Home');
  await expect(page.getByRole('heading', { name: 'France in 1000' })).toBeVisible();
  await expect(page.getByText('Tomato', { exact: true })).toBeVisible();
  await expectAccessible(page);
  await page.waitForTimeout(400);
  await page.screenshot({
    path: `test-results/time-${test.info().project.name}.png`,
    fullPage: true,
  });

  await page.goto('/recipes/ratatouille');
  await expect(page.getByRole('heading', { name: 'The journey of its foods' })).toBeVisible();
});

test('a memory leads to a dish, by questions', async ({ page }) => {
  test.setTimeout(60_000);
  await join(page, invite(), newHandle('dreamer'));
  await page.goto('/lost-dish');
  await expectAccessible(page);
  await page
    .getByLabel('What do you remember?')
    .fill('My aunt in Nice cooked aubergines, courgettes and tomatoes for hours.');
  await page.getByRole('button', { name: 'Open the case' }).click();
  await page
    .getByLabel('Was it eaten hot or cold?')
    .fill('Cold, the next day', { timeout: 20_000 });
  await expectAccessible(page);
  await page.getByRole('button', { name: 'Give the answers' }).click();
  await expect(page.getByText('A strong lead')).toBeVisible({ timeout: 20_000 });
  await expectAccessible(page);
  await page.waitForTimeout(1000);
  await page.screenshot({
    path: `test-results/memory-${test.info().project.name}.png`,
    fullPage: true,
  });
  await page.getByRole('link', { name: 'Open its recipe' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
});

/** Write in the journal that a dish was cooked today. */
async function cookIt(page: Page, slug: string) {
  await page.goto(`/recipes/${slug}`);
  await page.getByText('I cooked it', { exact: true }).click();
  await page.getByRole('button', { name: 'Write it down' }).click();
  await expect(page.getByRole('link', { name: 'See the passport' })).toBeVisible();
}

test('a dinner moves the journey, and the notebook is printed', async ({ page }) => {
  test.setTimeout(60_000);
  await join(page, invite(), newHandle('fogg'));
  await page.goto('/journey');
  await page.getByRole('button', { name: 'Leave today' }).click();
  await expect(page.getByRole('heading', { name: 'Dinner 1: France' })).toBeVisible();

  await cookIt(page, 'ratatouille');
  await page.goto('/journey');

  await expect(page.getByRole('heading', { name: /^Dinner 2: / })).toBeVisible();
  await expect(page.getByText(/^Ratatouille,/)).toBeVisible();
  await expectAccessible(page);
  await page.waitForTimeout(1800);
  await page.screenshot({
    path: `test-results/journey-${test.info().project.name}.png`,
    fullPage: true,
  });
  const download = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Print the notebook' }).click();
  await (await download).saveAs(`test-results/journey-${test.info().project.name}.pdf`);
});

test('who cooked both dishes votes, and sees the score', async ({ page }) => {
  test.setTimeout(60_000);
  const [first, second] =
    test.info().project.name === 'mobile'
      ? ['cacio-e-pepe', 'focaccia-genovese']
      : ['red-lentil-soup', 'tortilla-soup'];
  await join(page, invite(), newHandle('judge'));
  await cookIt(page, first);
  await cookIt(page, second);
  await page.goto(`/duels?recipe=${first}`);
  await page.getByLabel('Its rival').fill(second.replaceAll('-', ' '));
  // By its name: the first results may still answer an empty question.
  await page
    .getByRole('list', { name: 'Dishes found' })
    .getByRole('button', { name: new RegExp(second.replaceAll('-', ' '), 'i') })
    .click();
  await page.getByRole('button', { name: 'Start the duel' }).click();
  const ring = page
    .getByRole('article')
    .filter({ has: page.locator(`[href="/recipes/${first}"]`) });
  await expect(ring.getByText('You cooked it')).toHaveCount(2);
  await ring
    .getByRole('button', { name: /is better/ })
    .first()
    .click();
  await expect(ring.getByText('Votes: 1')).toBeVisible();
  await expectAccessible(page);
  await page.waitForTimeout(900);
  await page.screenshot({
    path: `test-results/duel-${test.info().project.name}.png`,
    fullPage: true,
  });
  await ring.getByRole('button', { name: 'Take this duel back' }).click();
  await ring.getByRole('button', { name: 'Take this duel back' }).click();
  await expect(ring).toBeHidden();
});

test('the weather leads to the countries that know it', async ({ page }) => {
  await page.goto('/weather?t=28&sky=rain&month=7');
  await expect(page.getByText(/^The same sky as you: /)).toBeVisible();
  await page.getByRole('radio', { name: 'Snow' }).check();
  await expect(page).toHaveURL(/sky=snow/);
  await expectAccessible(page);
  await page.waitForTimeout(900);
  await page.screenshot({
    path: `test-results/weather-${test.info().project.name}.png`,
    fullPage: true,
  });
});
