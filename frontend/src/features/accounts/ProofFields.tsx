import { Field } from '@/components/forms/Field';
import { t } from '@/i18n';
import type { Me } from '@/lib/api';

import { CodeField } from './CodeField';

/** Who is there? Asked again before a change that matters. */
export function ProofFields({ user }: { user: Me }) {
  return (
    <>
      <Field
        name="password"
        label={t('field.password')}
        type="password"
        autoComplete="current-password"
        required
      />
      {user.second_factor && <CodeField />}
    </>
  );
}
