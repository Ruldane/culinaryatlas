import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

test('from the recipe to the last step, with other servings', async ({ page, isMobile }) => {
  await page.goto('/recipes/jollof-rice');
  await page.getByRole('button', { name: 'More servings' }).click();
  await page.getByRole('button', { name: 'More servings' }).click();
  await page.getByRole('button', { name: 'More servings' }).click();
  await expect(page.getByLabel('600 g long grain rice')).toBeVisible();
  await page.getByRole('link', { name: 'Start cooking' }).click();

  await expect(page).toHaveURL('/recipes/jollof-rice/cook?servings=9');
  await page.getByText('Ingredients', { exact: true }).click();
  await expect(page.getByLabel('600 g long grain rice')).toBeVisible();
  for (let step = 1; step < 6; step += 1) await page.keyboard.press('ArrowRight');
  await page.getByRole('button', { name: 'Finish' }).click();
  await expect(page.getByRole('heading', { name: 'Ready to serve' })).toBeVisible();
  // The plate is served beside the words, never under the buttons.
  const plate = await page.locator('main section > svg').boundingBox();
  const words = await page.getByRole('heading', { name: 'Ready to serve' }).boundingBox();
  if (!isMobile) expect(plate?.x).toBeGreaterThan((words?.x ?? 0) + (words?.width ?? 0));

  await page.goBack();
  await expect(page).toHaveURL('/recipes/jollof-rice?servings=9');
});

test('a timer survives a change of step and a reload, and rings', async ({ page }) => {
  await page.clock.install();
  await page.goto('/recipes/jollof-rice/cook');
  while (!(await page.getByRole('timer').isVisible())) {
    await page.getByRole('button', { name: 'Next step' }).click();
  }
  await page.getByRole('button', { name: 'Start', exact: true }).click();
  await page.keyboard.press('ArrowRight');
  await expect(page.getByRole('list', { name: 'Timers' })).toBeVisible();
  await page.reload();
  await expect(page.getByRole('list', { name: 'Timers' })).toBeVisible();

  await page.clock.fastForward('02:00:00');

  await expect(page.getByRole('alert')).toContainText('time is up');
});

for (const [name, size] of [
  ['a phone', { width: 320, height: 640 }],
  ['a large screen', { width: 1440, height: 900 }],
] as const) {
  test(`the cooking mode is accessible on ${name}`, async ({ page }) => {
    await page.setViewportSize(size);
    await page.goto('/recipes/jollof-rice/cook');
    await expect(page.getByRole('button', { name: 'Next step' })).toBeInViewport();

    const { violations } = await new AxeBuilder({ page }).analyze();
    expect(violations).toEqual([]);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(size.width);
  });
}
