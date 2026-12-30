import { t } from '@/i18n';
import type { RecipeSummary } from '@/lib/api';

import { formatMinutes } from '@/i18n/quantity';

/** The whole time, with "about" when an AI estimated it. */
export function describeTime({
  total_minutes: total,
  estimated,
}: Pick<RecipeSummary, 'total_minutes' | 'estimated'>): string {
  const time = formatMinutes(total ?? 0);
  return estimated.includes('time') ? t('recipe.time.about', { time }) : time;
}
