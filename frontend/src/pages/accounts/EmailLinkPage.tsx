import { useState } from 'react';
import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { FormPage } from '@/components/forms/FormPage';
import { Notice } from '@/components/ui/Notice';
import { useLinkToken } from '@/features/accounts/useLinkToken';
import { t } from '@/i18n';
import { dataOf, resetPassword, verifyEmail } from '@/lib/api';

/**
 * Where the links of our emails arrive. A button uses the link, not the visit itself:
 * mail programs open links in advance, and each one works only once.
 */
export function EmailLinkPage({ kind }: { kind: 'verify' | 'reset' }) {
  const token = useLinkToken('token');
  const [done, setDone] = useState(false);

  if (!token) {
    return (
      <Notice title={t('link.missing.title')} text={t('link.missing.text')}>
        <Link to={kind === 'verify' ? '/resend' : '/recover'}>
          {t(kind === 'verify' ? 'signIn.resend' : 'signIn.forgotten')}
        </Link>
      </Notice>
    );
  }
  if (done) {
    return (
      <Notice title={t(`${kind}.done.title`)} text={t(`${kind}.done.text`)}>
        <Link to="/sign-in">{t('nav.signIn')}</Link>
      </Notice>
    );
  }
  return (
    <FormPage title={t(`${kind}.title`)} text={t(`${kind}.text`)}>
      <Form
        submitLabel={t(`${kind}.submit`)}
        onSubmit={async ({ password = '' }) => {
          if (kind === 'verify') await dataOf(verifyEmail({ body: { token } }));
          else await dataOf(resetPassword({ body: { token, password } }));
          setDone(true);
        }}
      >
        {kind === 'reset' && (
          <Field
            name="password"
            label={t('field.password.new')}
            hint={t('field.password.hint')}
            type="password"
            autoComplete="new-password"
            minLength={12}
            maxLength={128}
            required
          />
        )}
      </Form>
    </FormPage>
  );
}
