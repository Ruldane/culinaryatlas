import { t } from '@/i18n';
import type { NewSupper } from '@/lib/api';

export type Coin = NonNullable<NewSupper['coin']>;

export const COINS = ['smiles', 'songs', 'hugs', 'stories'] as const satisfies readonly Coin[];

/** Write a price in play money. */
export function writePrice(price: number, coin: Coin): string {
  if (price === 0) return t('coin.free');
  return price === 1 ? t(`coin.${coin}.one`) : t(`coin.${coin}.many`, { price: String(price) });
}
