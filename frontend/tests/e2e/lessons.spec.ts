import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

import { expectToFit } from './fits';

const picture = (name: string) => `test-results/${name}-${test.info().project.name}.png`;

test('a word of the recipe shows its gesture', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 800 });
  await page.goto('/recipes/ratatouille');
  const method = page.getByRole('region', { name: 'Method' });
  const word = method.getByRole('button').first();
  await word.click();

  const dialog = page.getByRole('dialog');
  await expect(dialog.getByRole('listitem')).toHaveCount(3);
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.screenshot({ path: picture('gesture') });
  await page.keyboard.press('Escape');
  await expect(dialog).toHaveCount(0);
  await expect(word).toBeFocused();
  await expectToFit(page);

  // While cooking too, and the arrows do not turn the page behind the drawing.
  await page.goto('/recipes/ratatouille/cook');
  await expect(page.getByRole('heading', { level: 2 })).toBeVisible();
  const cooking = page.locator('main [aria-live] p button').first();
  while (!(await cooking.isVisible())) await page.keyboard.press('ArrowRight');
  const step = await page.getByRole('heading', { level: 2 }).textContent();
  await cooking.click();
  await page.keyboard.press('ArrowRight');
  await page.keyboard.press('Escape');
  await expect(page.getByRole('heading', { level: 2 })).toHaveText(step ?? '');
});

test('the school shows its gestures, in French too', async ({ page }) => {
  await page.goto('/school');
  await expect(page.getByRole('main').getByRole('listitem')).toHaveCount(22);
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await page.screenshot({ path: picture('school'), fullPage: true });
  await page.setViewportSize({ width: 320, height: 800 });
  await expectToFit(page);
  await page.getByRole('button', { name: 'Français' }).click();
  await expect(page.getByRole('button', { name: /^Pocher/ })).toBeVisible();
});

test('a recipe is shared with a child', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 800 });
  await page.goto('/recipes/ratatouille');
  await page.getByRole('link', { name: 'Cook it with a child' }).click();
  await expect(page.getByText(/^Steps for the child/)).toBeVisible();
  await page.getByRole('radio', { name: '9 to 12' }).check();
  await expect(page.getByRole('main').getByText('Together', { exact: true }).first()).toBeVisible();
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
  await expectToFit(page);
  await page.screenshot({ path: picture('chefs'), fullPage: true });
});
