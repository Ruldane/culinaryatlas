import { Field } from '@/components/forms/Field';
import { UNIT_CHOICES } from '@/features/recipes/units';
import { t } from '@/i18n';

interface MeasureFieldsProps {
  quantity?: string | null;
  unit?: string | null;
}

/** How much, and in which unit. Both can stay empty. */
export function MeasureFields({ quantity, unit }: MeasureFieldsProps) {
  return (
    <>
      <Field
        name="quantity"
        label={t('pantry.quantity')}
        inputMode="decimal"
        maxLength={12}
        autoComplete="off"
        defaultValue={quantity ?? ''}
      />
      <Field
        name="unit"
        label={t('pantry.unit')}
        choices={UNIT_CHOICES}
        defaultValue={unit ?? ''}
      />
    </>
  );
}
