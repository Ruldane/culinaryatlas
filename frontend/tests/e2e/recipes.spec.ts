import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

test('a recipe shows its ingredients, its method and its origin', async ({ page }) => {
  await page.goto('/recipes/jollof-rice');

  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Jollof rice');
  await expect(page.getByText('Written by an AI. Nobody has tested it')).toBeVisible();
  await expect(page.getByLabel('400 g long grain rice')).toBeVisible();
  await expect(page.getByRole('region', { name: 'Method' }).getByRole('listitem')).toHaveCount(6);
  // The dish of the drawn plate, which loads after the text.
  await expect(page.locator('article svg path').first()).toBeAttached();
});

for (const slug of ['jollof-rice', 'quick-cucumber-pickles']) {
  test(`${slug} is accessible and fits a narrow screen`, async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 800 });
    await page.goto(`/recipes/${slug}`);
    await expect(page.locator('article svg path').first()).toBeAttached();

    const { violations } = await new AxeBuilder({ page }).analyze();
    expect(violations).toEqual([]);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
  });
}
