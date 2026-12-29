import { useState } from 'react';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { Notice } from '@/components/ui/Notice';
import { useLinkToken } from '@/features/accounts/useLinkToken';
import { WelcomePage } from '@/features/accounts/WelcomePage';
import { t } from '@/i18n';
import { dataOf, register } from '@/lib/api';

export function RegisterPage() {
  const invitation = useLinkToken('invitation');
  const [sentTo, setSentTo] = useState<string>();

  if (!invitation) {
    return <Notice title={t('register.closed.title')} text={t('register.closed.text')} />;
  }
  if (sentTo) {
    return (
      <Notice title={t('register.done.title')} text={t('register.done.text', { email: sentTo })} />
    );
  }
  return (
    <WelcomePage title={t('register.title')} text={t('register.text')}>
      <Form
        submitLabel={t('register.submit')}
        onSubmit={async ({ email = '', password = '', handle = '', display_name = '' }) => {
          await dataOf(register({ body: { invitation, email, password, handle, display_name } }));
          setSentTo(email);
        }}
      >
        <Field
          name="display_name"
          label={t('field.display_name')}
          autoComplete="name"
          maxLength={60}
          required
        />
        <Field
          name="handle"
          label={t('field.handle')}
          hint={t('field.handle.hint')}
          autoComplete="off"
          autoCapitalize="none"
          maxLength={30}
          required
        />
        <Field
          name="email"
          label={t('field.email')}
          type="email"
          autoComplete="username"
          required
        />
        <Field
          name="password"
          label={t('field.password')}
          hint={t('field.password.hint')}
          type="password"
          autoComplete="new-password"
          minLength={12}
          maxLength={128}
          required
        />
      </Form>
    </WelcomePage>
  );
}
