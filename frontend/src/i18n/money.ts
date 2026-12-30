import { language } from '@/i18n';

/** Write an amount in a currency: €1.20 in English, 1,20 € in French. */
export function formatMoney(amount: string, currency: string): string {
  return new Intl.NumberFormat(language, { style: 'currency', currency }).format(Number(amount));
}
