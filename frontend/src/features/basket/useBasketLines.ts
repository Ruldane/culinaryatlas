import { keepPreviousData, useQuery } from '@tanstack/react-query';

import { type Basket, dataOf, fillBasket, printBasket } from '@/lib/api';
import { language } from '@/i18n';
import { today } from '@/i18n/days';
import { saveFile } from '@/lib/download';

import type { BasketItem } from './basket';

export function toOrder(items: readonly BasketItem[], usePantry: boolean): Basket {
  return {
    recipes: items.map(({ slug, servings }) => ({ slug, servings })),
    use_pantry: usePantry,
  };
}

/** Add up the ingredients. The server knows the recipes, the units and the aisles. */
export function useBasketLines(order: Basket) {
  return useQuery({
    queryKey: ['basket', order],
    queryFn: ({ signal }) => dataOf(fillBasket({ body: order, signal })),
    enabled: order.recipes.length > 0,
    // While the servings change, the old lines stay in sight.
    placeholderData: keepPreviousData,
  });
}

/** Make the shopping list on paper, and hand it to the browser. */
export async function downloadBasket(order: Basket, shop?: string): Promise<void> {
  const query = { today: today(), language, shop };
  const file = await dataOf(printBasket({ body: order, query, parseAs: 'blob' }));
  saveFile(`shopping-${today()}.pdf`, file, 'application/pdf');
}
