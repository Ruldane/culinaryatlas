import { expect, type Page } from '@playwright/test';

/**
 * Nothing that is read or pressed goes past the edge.
 *
 * The frame of the site clips what overflows, so the width of the page says nothing about it:
 * each control and each text is measured. What scrolls on purpose in its own box is left out.
 */
export async function expectToFit(page: Page) {
  const cut = await page.evaluate(() => {
    const own = (element: Element) =>
      [...element.childNodes].some((node) => node.nodeType === 3 && node.textContent?.trim());
    const scrolls = (element: Element | null): boolean =>
      element !== null &&
      element.localName !== 'main' &&
      (getComputedStyle(element).overflowX !== 'visible' || scrolls(element.parentElement));
    return [...document.querySelectorAll('main *')]
      .filter((element) => element.matches('button, a, input, select, textarea') || own(element))
      .filter((element) => {
        const { width, right, left } = element.getBoundingClientRect();
        const outside = right > document.documentElement.clientWidth + 1 || left < -1;
        return width > 1 && outside && !element.closest('svg') && !scrolls(element.parentElement);
      })
      .map((element) => `${element.localName}: ${(element.textContent || '').trim().slice(0, 40)}`);
  });
  expect(cut).toEqual([]);
}
