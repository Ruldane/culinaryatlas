import { t } from '@/i18n';

/** Machines that change how a dish is cooked. */
const COOKERS = [
  'oven',
  'stovetop',
  'microwave',
  'air_fryer',
  'slow_cooker',
  'pressure_cooker',
  'rice_cooker',
  'steamer',
  'grill',
] as const;

type Choice = readonly [value: string, label: string];

export const ADAPTED_TO: Choice[] = [
  ['', t('assistant.same')],
  ...COOKERS.map((name) => [name, t(`appliance.${name}`)] as const),
];

export const SIZES: Choice[] = [
  ['', t('assistant.same')],
  ...[1, 2, 3, 4, 6, 8, 10, 12].map((size) => [String(size), String(size)] as const),
];
