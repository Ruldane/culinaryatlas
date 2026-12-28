import type { ComponentProps } from 'react';

import { Field } from '@/components/forms/Field';
import { t } from '@/i18n';

/** The code of the phone. Phones and password managers can fill it in. */
export function CodeField({
  hint = t('field.code.hint'),
  ...input
}: Partial<ComponentProps<typeof Field>>) {
  return (
    <Field
      {...input}
      name="code"
      label={t('field.code')}
      hint={hint}
      autoComplete="one-time-code"
      maxLength={40}
      required
    />
  );
}
