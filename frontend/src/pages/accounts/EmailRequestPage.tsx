import { useState } from 'react';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { Notice } from '@/components/ui/Notice';
import { WelcomePage } from '@/features/accounts/WelcomePage';
import { t } from '@/i18n';
import { dataOf, requestRecovery, requestVerification } from '@/lib/api';

const REQUESTS = { recover: requestRecovery, resend: requestVerification };

/** Ask for an email: a recovery link, or the confirmation link again. */
export function EmailRequestPage({ kind }: { kind: keyof typeof REQUESTS }) {
  const [sentTo, setSentTo] = useState<string>();
  if (sentTo) {
    return (
      <Notice title={t('recover.done.title')} text={t(`${kind}.done.text`, { email: sentTo })} />
    );
  }
  return (
    <WelcomePage title={t(`${kind}.title`)} text={t(`${kind}.text`)}>
      <Form
        submitLabel={t('recover.submit')}
        onSubmit={async ({ email = '' }) => {
          await dataOf(REQUESTS[kind]({ body: { email } }));
          setSentTo(email);
        }}
      >
        <Field
          name="email"
          label={t('field.email')}
          type="email"
          autoComplete="username"
          required
        />
      </Form>
    </WelcomePage>
  );
}
