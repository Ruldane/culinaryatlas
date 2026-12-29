import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';

import {
  addShop,
  type Basket,
  dataOf,
  estimateBasket,
  forgetPrice,
  getPriceSearch,
  listShops,
  type NewPrice,
  type NewShop,
  notePrices,
  type PriceSearch,
  removeShop,
  searchPrices,
} from '@/lib/api';
import { readStored, store } from '@/lib/stored';

const NAME = 'shop';
const SHOPS = ['shops'];
const ESTIMATES = ['estimate'];
const POLL_MS = 1500;

/** The shops of the person, and the one chosen in this browser. */
export function useShops(signedIn: boolean) {
  const queries = useQueryClient();
  const [wanted, setWanted] = useState(() => readStored(NAME) ?? '');
  const { data } = useQuery({
    queryKey: SHOPS,
    queryFn: ({ signal }) => dataOf(listShops({ signal })),
    enabled: signedIn,
  });
  function choose(id: string) {
    store(NAME, id);
    setWanted(id);
  }
  return {
    shops: data?.items,
    canSearch: data?.can_search ?? false,
    // A shop that was taken out on another device is not here any more.
    chosen: signedIn ? data?.items.find(({ id }) => id === wanted) : undefined,
    choose,
    add: async (body: NewShop) => {
      const shop = await dataOf(addShop({ body }));
      await queries.invalidateQueries({ queryKey: SHOPS });
      choose(shop.id);
      return shop;
    },
    remove: async (id: string) => {
      await dataOf(removeShop({ path: { shop_id: id } }));
      choose('');
      await queries.invalidateQueries({ queryKey: SHOPS });
    },
  };
}

export type ShopChoice = ReturnType<typeof useShops>;

/** What the basket costs in a shop, roughly. The server counts the packets. */
export function useEstimate(shopId: string | undefined, order: Basket) {
  return useQuery({
    queryKey: [...ESTIMATES, shopId, order],
    queryFn: ({ signal }) =>
      dataOf(estimateBasket({ path: { shop_id: shopId ?? '' }, body: order, signal })),
    enabled: Boolean(shopId) && order.recipes.length > 0,
    // While the servings change, the old total stays in sight. Never that of another shop.
    placeholderData: (previous, query) => (query?.queryKey[1] === shopId ? previous : undefined),
  });
}

/** Write a price, or forget one. Every estimate then changes. */
export function usePrices(shopId: string) {
  const queries = useQueryClient();
  const refresh = async () => {
    await queries.invalidateQueries({ queryKey: ESTIMATES });
    await queries.invalidateQueries({ queryKey: ['plate'] });
  };
  return {
    note: async (price: NewPrice) => {
      await dataOf(notePrices({ path: { shop_id: shopId }, body: { prices: [price] } }));
      await refresh();
    },
    forget: async (priceId: string) => {
      await dataOf(forgetPrice({ path: { shop_id: shopId, price_id: priceId } }));
      await refresh();
    },
  };
}

const isOver = (search: PriceSearch | undefined) =>
  search?.status === 'succeeded' || search?.status === 'failed';

/** Let the model of the site look online, then wait for what it found. */
export function usePriceSearch(shopId: string, basket: Basket) {
  const queries = useQueryClient();
  const request = useMutation({
    mutationFn: () => dataOf(searchPrices({ body: { shop_id: shopId, basket } })),
  });
  const id = request.data?.id;
  const { data, error } = useQuery({
    queryKey: ['price-search', id],
    queryFn: async ({ signal }) => {
      const search = await dataOf(getPriceSearch({ path: { search_id: id ?? '' }, signal }));
      if (isOver(search)) await queries.invalidateQueries({ queryKey: ESTIMATES });
      return search;
    },
    enabled: Boolean(id),
    refetchInterval: ({ state }) => (isOver(state.data) ? false : POLL_MS),
  });
  const problem = request.error ?? error;
  return {
    start: () => {
      request.mutate();
    },
    result: isOver(data) ? data : undefined,
    problem,
    working: request.isPending || Boolean(id && !problem && !isOver(data)),
  };
}
