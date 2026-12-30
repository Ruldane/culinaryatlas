import AxeBuilder from '@axe-core/playwright';
import { expect, type Page, test } from '@playwright/test';

import { expectToFit } from './fits';
import { invite, join, newHandle } from './people';

/** Draw a real photo in the browser, so that no picture has to be kept in the repository. */
async function drawPhoto(page: Page): Promise<Buffer> {
  const base64 = await page.evaluate(() => {
    const canvas = Object.assign(document.createElement('canvas'), { width: 900, height: 700 });
    const pen = canvas.getContext('2d');
    if (!pen) throw new Error('no canvas');
    pen.fillStyle = '#b84b2a';
    pen.fillRect(0, 0, 900, 700);
    pen.fillStyle = '#e2a933';
    pen.fillRect(300, 200, 300, 300);
    return canvas.toDataURL('image/jpeg').split(',')[1] ?? '';
  });
  return Buffer.from(base64, 'base64');
}

test('a cook writes a recipe with a photo, and readers see it once approved', async ({
  page,
  browser,
}) => {
  test.setTimeout(60_000);
  const cook = newHandle('cook');
  const dish = `Lentils of ${cook}`;
  await join(page, invite(), cook);
  await page
    .getByRole('navigation', { name: 'Main' })
    .getByRole('link', { name: 'My kitchen' })
    .click();
  await page.getByRole('link', { name: 'Studio' }).click();
  await page.getByRole('button', { name: 'Write a recipe' }).click();

  await page.getByLabel('Name of the dish').fill(dish);
  await page.getByLabel('In a few words').fill('A pot for two evenings.');
  await page.getByLabel('Serves').fill('4');
  await page.getByLabel('Add a country').selectOption('France');
  await page.getByLabel('Quantity').fill('1 1/2');
  await page.getByLabel('Unit').selectOption('cup');
  await page.getByLabel('Ingredient', { exact: true }).fill('green lentils');
  await page.getByLabel('Ingredient', { exact: true }).press('Enter');
  await page.keyboard.type('2');
  await page.getByLabel('Ingredient', { exact: true }).nth(1).fill('carrots');
  await page.getByLabel('Timer, min').fill('30');
  await page.getByLabel('Choose a photo of the dish').setInputFiles({
    name: 'dish.jpg',
    mimeType: 'image/jpeg',
    buffer: await drawPhoto(page),
  });
  await expect(page.getByText('Press the plate to change the photo.')).toBeVisible();

  // The step has a timer but no words, and nobody has described the photo.
  await page.getByLabel(/I wrote this text/).check();
  await page.getByRole('button', { name: 'Send for approval' }).click();
  await expect(page.getByRole('alert')).toHaveText(
    'Something is missing. Check the marked fields.',
  );
  await expect(page.getByText('Say what to do.')).toBeVisible();
  await expect(page.getByText('Say what the photo shows.')).toBeVisible();
  const { violations } = await new AxeBuilder({ page }).analyze();
  expect(violations).toEqual([]);

  await page.getByLabel('What to do').fill('Simmer until soft.');
  await page.getByLabel('What the photo shows').fill('A red plate of lentils');
  await page.getByRole('button', { name: 'Preview' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText(dish);
  await expect(page.getByRole('img', { name: 'A red plate of lentils' })).toBeVisible();
  await page.getByRole('link', { name: 'Back to the editor' }).click();
  await page.getByLabel(/I wrote this text/).check();
  await page.getByRole('button', { name: 'Send for approval' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('In good hands');

  const admin = await browser.newPage();
  await join(admin, invite('administrator'), newHandle('chief'));
  await admin.goto('/kitchen');
  await admin.getByRole('link', { name: 'Recipes to approve' }).click();
  await admin.getByRole('link', { name: dish }).click();
  await expect(admin.getByText('Simmer until soft.')).toBeVisible();
  await admin.getByRole('button', { name: 'Approve and publish' }).click();
  await expect(admin.getByRole('heading', { level: 1 })).not.toHaveText(dish);
  await admin.goto('/admin/reviews');
  await expect(admin.getByRole('heading', { level: 1 })).toHaveText('Recipes to approve');
  await expect(admin.getByRole('link', { name: dish })).toHaveCount(0);
  await admin.close();

  const reader = await browser.newPage();
  await reader.goto(`/recipes?q=${encodeURIComponent(dish)}`);
  await reader.getByRole('link', { name: dish }).first().click();
  await expect(reader.getByText('1½ cups green lentils')).toBeVisible();
  const photo = reader.getByRole('img', { name: 'A red plate of lentils' });
  await expect(photo).toBeVisible();
  // The drawing would take its place if the picture could not be read.
  const address = await photo.locator('image').getAttribute('href');
  const picture = await reader.request.get(address ?? '');
  expect([picture.status(), picture.headers()['content-type']]).toEqual([200, 'image/webp']);
  await reader.close();

  // The cook ends by removing it, which also cleans the shared atlas of the tests.
  await page.goto('/studio');
  await page.getByRole('link', { name: dish }).click();
  await page.getByRole('button', { name: 'Delete this recipe' }).click();
  await page.getByRole('button', { name: 'Delete for good' }).click();
  await expect(page.getByText('Nothing here yet.')).toBeVisible();
});

test('the editor fits a narrow screen, and warns before unsaved words are lost', async ({
  page,
}) => {
  test.slow();
  await page.setViewportSize({ width: 320, height: 800 });
  await join(page, invite(), newHandle('cook'));
  await page.goto('/studio');
  await page.getByRole('button', { name: 'Write a recipe' }).click();
  await page.getByLabel('Name of the dish').fill('Soup');
  await expectToFit(page);

  await page.getByRole('link', { name: 'Atlas', exact: true }).click();
  await page.getByRole('button', { name: 'Stay here' }).click();
  await expect(page.getByLabel('Name of the dish')).toHaveValue('Soup');
  await page.getByRole('button', { name: 'Save' }).click();
  await expect(page.getByText('Saved.')).toBeVisible();
  await page.reload();
  await expect(page.getByLabel('Name of the dish')).toHaveValue('Soup');
});
