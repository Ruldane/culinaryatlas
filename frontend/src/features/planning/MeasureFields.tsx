import { Field } from '@/components/forms/Field';
import { UNIT_CHOICES } from '@/features/recipes/units';
import { t } from '@/i18n';

interface MeasureFieldsProps {
  /** For a form with several lines. */
  prefix?: string;
  quantity?: string | null;
  unit?: string | null;
}

/** How much, and in which unit. Both can stay empty. */
export function MeasureFields({ prefix = '', quantity, unit }: MeasureFieldsProps) {
  return (
    <>
      <Field
        name={`${prefix}quantity`}
        label={t('pantry.quantity')}
        inputMode="decimal"
        maxLength={12}
        autoComplete="off"
        defaultValue={quantity ?? ''}
      />
      <Field
        name={`${prefix}unit`}
        label={t('pantry.unit')}
        choices={UNIT_CHOICES}
        defaultValue={unit ?? ''}
      />
    </>
  );
}
