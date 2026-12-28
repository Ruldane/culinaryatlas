import { t } from '@/i18n';

/** The units that the server knows. */
export const UNITS = [
  'g',
  'kg',
  'ml',
  'l',
  'tsp',
  'tbsp',
  'cup',
  'oz',
  'lb',
  'clove',
  'slice',
  'sprig',
  'bunch',
  'can',
] as const;

export type Unit = (typeof UNITS)[number];

/** For a field: "no unit" first. */
export const UNIT_CHOICES = [
  ['', t('unit.none')] as const,
  ...UNITS.map((unit) => [unit, t(`unit.${unit}`)] as const),
];

/** Read the two fields of a quantity. The server refuses what is not a number. */
export function readMeasure({ quantity = '', unit = '' }: Record<string, string>) {
  return {
    quantity: quantity.trim().replace(',', '.') || null,
    unit: (unit || null) as Unit | null,
  };
}
