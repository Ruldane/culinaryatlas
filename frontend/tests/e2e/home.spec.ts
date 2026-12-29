import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

test('the home page shows the state of the real services', async ({ page }) => {
  await page.goto('/');

  await expect(page.getByRole('heading', { level: 1 })).toHaveText(
    'A cookbook laid out like an atlas.',
  );
  await expect(page.getByRole('contentinfo').getByRole('status')).toHaveText('Service online');
});

test('an unknown address leads back home, from the keyboard', async ({ page }) => {
  await page.goto('/no/such/page');
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Off the map');

  await page.getByRole('link', { name: 'Back to the home page' }).press('Enter');
  await expect(page).toHaveURL('/');
});

test('the first Tab reaches the link that skips to the content', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  await page.keyboard.press('Tab');

  const skip = page.getByRole('link', { name: 'Skip to content' });
  await expect(skip).toBeFocused();
  await expect(skip).toBeInViewport();
  await page.keyboard.press('Enter');
  await expect(page.getByRole('main')).toBeFocused();
});

const PAGES = ['/', '/atlas', '/atlas/JP', '/atlas/IS', '/recipes', '/privacy', '/rules'];

for (const path of [...PAGES, '/no/such/page']) {
  test(`axe finds no accessibility problem on ${path}`, async ({ page }) => {
    await page.goto(path);
    await expect(page.getByRole('contentinfo').getByRole('status')).toHaveText('Service online');

    const { violations } = await new AxeBuilder({ page }).analyze();
    expect(violations).toEqual([]);
  });
}

for (const path of ['/atlas', '/atlas/GB', '/recipes', '/recipes?query=soup']) {
  test(`${path} fits a narrow screen`, async ({ page }) => {
    await page.setViewportSize({ width: 320, height: 800 });
    await page.goto(path);
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    await page.waitForLoadState('networkidle');

    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320);
    // clip hides an overflow from scrollWidth: the frame itself must not grow either.
    expect((await page.getByRole('main').boundingBox())?.width).toBe(320);
  });
}

for (const width of [320, 768, 1440]) {
  test(`nothing overflows at ${width}px`, async ({ page }, testInfo) => {
    await page.setViewportSize({ width, height: 900 });
    await page.goto('/');
    await expect(page.getByRole('contentinfo').getByRole('status')).toHaveText('Service online');

    const scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth);
    expect(scrollWidth).toBeLessThanOrEqual(width);
    // clip hides an overflow from scrollWidth, so the texts are measured one by one.
    for (const text of await page.locator('h1, h2, h3, p').all()) {
      const box = await text.boundingBox();
      expect((box?.x ?? 0) + (box?.width ?? 0)).toBeLessThanOrEqual(width);
    }
    await testInfo.attach(`home-${width}`, {
      body: await page.screenshot({ fullPage: true, animations: 'disabled' }),
      contentType: 'image/png',
    });
  });
}

for (const width of [840, 1024, 1440, 1920]) {
  test(`the title stays clear of the plate at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    await page.goto('/');
    await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
    await page.evaluate(() => document.fonts.ready);

    const gap = await page.evaluate(() => {
      const text = document.createRange();
      text.selectNodeContents(document.querySelector('h1') as HTMLElement);
      const right = Math.max(...Array.from(text.getClientRects(), (line) => line.right));
      return (
        (document.querySelector('main svg') as SVGElement).getBoundingClientRect().left - right
      );
    });
    expect(gap).toBeGreaterThan(0);
  });
}

test('the licenses of the fonts and the programs travel with the site', async ({ page }) => {
  await page.goto('/licenses.txt');

  await expect(page.locator('body')).toContainText('SIL OPEN FONT LICENSE');
  await expect(page.locator('body')).toContainText('react-dom');
});

test('nothing moves when the reader asks for reduced motion', async ({ page }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await page.goto('/');
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();

  expect(await page.evaluate(() => document.getAnimations().length)).toBe(0);
});
