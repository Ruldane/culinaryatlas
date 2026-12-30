import { formatNumber, hasMessage, t } from '@/i18n';
import type { IngredientItem } from '@/lib/api';

type Amount = Pick<IngredientItem, 'quantity' | 'quantity_max' | 'unit'>;

const FRACTIONS = [
  [0, ''],
  [1 / 4, '¼'],
  [1 / 3, '⅓'],
  [1 / 2, '½'],
  [2 / 3, '⅔'],
  [3 / 4, '¾'],
  [1, ''],
] as const;
// Closer than this, a cook cannot tell the difference.
const TOLERANCE = 0.03;

/** Metric units, by pairs: [small, large], where one large is 1000 small. */
const METRIC = [
  ['g', 'kg'],
  ['ml', 'l'],
] as const;

function toPrecision(value: number, digits: number): string {
  return formatNumber(Number(value.toPrecision(digits)));
}

/** Weighed or poured: no fraction, and no more precision than a kitchen scale. */
function roundMetric(value: number): number {
  if (value >= 100) return Math.round(value / 5) * 5;
  if (value >= 10) return Math.round(value);
  return Math.max(Number(value.toFixed(1)), 0.1);
}

/** Counted, or measured with a spoon: ½ is easier than 0.5. */
function formatCount(value: number): string {
  const whole = Math.floor(value);
  for (const [fraction, sign] of FRACTIONS) {
    if (Math.abs(value - whole - fraction) > TOLERANCE) continue;
    const units = whole + (fraction === 1 ? 1 : 0);
    if (units > 0 || sign) return `${units > 0 ? String(units) : ''}${sign}`;
  }
  return toPrecision(value, value >= 1 ? 2 : 1);
}

function nameUnit(unit: string, amount: number): string {
  const many = `unit.${unit}.many`;
  if (amount > 1 && hasMessage(many)) return t(many);
  const one = `unit.${unit}`;
  return hasMessage(one) ? t(one) : unit;
}

/** Change the scaled values to the metric unit that reads best, and round them. */
function convertMetric(values: number[], unit: string): { values: string[]; unit: string } | null {
  const pair = METRIC.find((units) => units.some((name) => name === unit));
  if (!pair) return null;
  const small = values.map((value) => roundMetric(unit === pair[1] ? value * 1000 : value));
  if (Math.min(...small) < 1000) return { values: small.map(formatNumber), unit: pair[0] };
  return { values: small.map((value) => toPrecision(value / 1000, 3)), unit: pair[1] };
}

/** Write a quantity, multiplied by a factor. Without a factor, it reads as the author wrote it. */
export function formatQuantity({ quantity, quantity_max, unit }: Amount, factor = 1): string {
  if (quantity === null) return '';
  const values = [quantity, ...(quantity_max === null ? [] : [quantity_max])].map(
    (value) => Number(value) * factor,
  );
  const metric = unit ? convertMetric(values, unit) : null;
  let texts: string[];
  let shownUnit = unit;
  if (metric && factor === 1) texts = values.map(formatNumber);
  else if (metric) ({ values: texts, unit: shownUnit } = metric);
  else texts = values.map(formatCount);
  const [from = '', to] = texts;
  const amount = to === undefined ? from : t('quantity.range', { from, to });
  return shownUnit ? `${amount} ${nameUnit(shownUnit, Math.max(...values))}` : amount;
}

export function formatMinutes(total: number): string {
  const hours = Math.floor(total / 60);
  const minutes = total % 60;
  if (hours === 0) return t('time.minutes', { minutes });
  return minutes === 0 ? t('time.hours', { hours }) : t('time.both', { hours, minutes });
}

/** Length of a timer. Whole minutes need no seconds. */
export function formatDuration(seconds: number): string {
  const minutes = Math.floor(seconds / 60);
  if (seconds % 60 === 0) return formatMinutes(minutes);
  const rest = t('time.seconds', { seconds: seconds % 60 });
  return minutes === 0 ? rest : `${formatMinutes(minutes)} ${rest}`;
}
