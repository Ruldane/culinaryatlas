import AxeBuilder from '@axe-core/playwright';
import { expect, type Page, test } from '@playwright/test';

import { invite, join, newHandle } from './people';

async function expectAccessible(page: Page) {
  expect((await new AxeBuilder({ page }).analyze()).violations).toEqual([]);
}

test('a photo of the shelves is checked line by line before the pantry changes', async ({
  page,
}) => {
  await join(page, invite(), newHandle('shelf'));
  await page.goto('/pantry');
  await page.getByRole('link', { name: 'Add from a photo' }).click();
  await expect(page.getByText(/then deleted from this site/)).toBeVisible();
  await expectAccessible(page);

  await page.getByLabel('Choose or take a photo').setInputFiles({
    name: 'shelf.png',
    mimeType: 'image/png',
    buffer: await drawShelf(page),
  });

  await expect(page.getByRole('checkbox', { name: 'Add egg' })).toBeChecked({ timeout: 20_000 });
  await expect(page.getByRole('checkbox', { name: /Add cream/ })).not.toBeChecked();
  await expectAccessible(page);
  await page.getByRole('button', { name: 'Add what is ticked' }).click();

  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Pantry');
  await expect(page.getByRole('button', { name: /Take out .*egg/i })).toBeVisible();
  await expect(page.getByRole('button', { name: /Take out .*cream/i })).toHaveCount(0);
});

test('the site is read in French, with a recipe translated on request', async ({ page }) => {
  await join(page, invite(), newHandle('lectrice'));
  await page.goto('/');
  await page.getByRole('button', { name: 'Français' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText(
    'Un livre de cuisine qui se lit comme un atlas.',
  );
  await expect(page.locator('html')).toHaveAttribute('lang', 'fr');
  await expectAccessible(page);
  await page.goto('/atlas');
  await expect(page.getByRole('link', { name: 'Espagne' }).first()).toBeVisible();

  await page.goto('/recipes/potato-tortilla');
  const ask = page.getByRole('button', { name: 'Traduire cette recette' });
  // Another run of this test may have asked before: one translation serves everybody.
  await expect(ask.or(page.getByText(/Traduite par une IA/))).toBeVisible();
  if (await ask.isVisible()) await ask.click();
  await expect(page.getByText(/Traduite par une IA/)).toBeVisible({ timeout: 20_000 });
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('French: Potato tortilla');
  await expectAccessible(page);

  await page.getByRole('button', { name: 'Voir l’originale' }).click();
  await expect(page.getByRole('heading', { level: 1 })).toHaveText('Potato tortilla');
  await page.getByRole('button', { name: 'English' }).click();
  await expect(page.getByRole('heading', { name: 'Ingredients' })).toBeVisible();
});

test('a voice changes the step after consent', async ({ page }) => {
  await page.addInitScript(() => {
    class Recognition {
      onresult: ((event: unknown) => void) | null = null;
      start() {
        Object.assign(window, {
          say: (transcript: string) =>
            this.onresult?.({ resultIndex: 0, results: [[{ transcript }]] }),
        });
      }
      abort() {
        Object.assign(window, { say: undefined });
      }
    }
    Object.assign(window, { SpeechRecognition: undefined, webkitSpeechRecognition: Recognition });
  });
  await page.goto('/recipes/potato-tortilla/cook');
  await page.getByRole('button', { name: 'Listen to my voice' }).click();
  await expect(page.getByText(/may send what it hears/)).toBeVisible();
  await expectAccessible(page);
  await page.getByRole('button', { name: 'Start listening' }).click();
  await expect(page.getByText(/^Listening\./)).toBeVisible();

  const say = (words: string) =>
    page.evaluate((heard) => {
      (window as unknown as { say: (words: string) => void }).say(heard);
    }, words);
  const step = (number: number) =>
    page.getByRole('heading', { name: new RegExp(`^Step ${String(number)} of`) });
  await expect(step(1)).toBeVisible();
  await say('next');
  await expect(step(2)).toBeVisible();
  await say('the pan is on the next shelf');
  await expect(step(2)).toBeVisible();
  await say('stop listening');
  await expect(page.getByRole('button', { name: 'Listen to my voice' })).toBeVisible();
  await expectAccessible(page);
});

/** A picture large enough for the server. What it shows does not matter to the test model. */
async function drawShelf(page: Page): Promise<Buffer> {
  const encoded = await page.evaluate(() => {
    const canvas = Object.assign(document.createElement('canvas'), { width: 400, height: 300 });
    canvas.getContext('2d')?.fillRect(40, 40, 200, 100);
    return canvas.toDataURL('image/png').split(',')[1] ?? '';
  });
  return Buffer.from(encoded, 'base64');
}
