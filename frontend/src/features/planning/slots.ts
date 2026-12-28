import { t } from '@/i18n';

/** The meals of a day, for a field. */
export const SLOT_CHOICES = [
  ['breakfast', t('plan.slot.breakfast')],
  ['lunch', t('plan.slot.lunch')],
  ['dinner', t('plan.slot.dinner')],
  ['snack', t('plan.slot.snack')],
] as const;
