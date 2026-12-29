import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { focusOnShow } from '@/components/ui/focus';
import { CodeField } from '@/features/accounts/CodeField';
import { useSignIn } from '@/features/accounts/useSession';
import { WelcomePage } from '@/features/accounts/WelcomePage';
import { t } from '@/i18n';
import { ApiFailure } from '@/lib/api';

import styles from './accounts.module.css';

function isCodeRequired(error: unknown) {
  return error instanceof ApiFailure && error.code === 'code_required';
}

export function SignInPage() {
  const signIn = useSignIn();
  const [needsCode, setNeedsCode] = useState(false);
  const navigate = useNavigate();
  const state = useLocation().state as { from?: string } | null;

  return (
    <WelcomePage
      title={t('signIn.title')}
      text={t('signIn.text')}
      aside={
        <ul className={styles.links}>
          <li>
            <Link to="/recover">{t('signIn.forgotten')}</Link>
          </li>
          <li>
            <Link to="/resend">{t('signIn.resend')}</Link>
          </li>
        </ul>
      }
    >
      <Form
        submitLabel={t('signIn.submit')}
        onSubmit={async ({ email = '', password = '', code = '' }) => {
          try {
            await signIn(email, password, code);
          } catch (error) {
            // Not a failure: the password was right, and the code can now be typed.
            if (needsCode || !isCodeRequired(error)) throw error;
            setNeedsCode(true);
            return;
          }
          await navigate(state?.from ?? '/account', { replace: true });
        }}
      >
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
          type="password"
          autoComplete="current-password"
          required
        />
        {needsCode && <CodeField hint={t('signIn.code')} ref={focusOnShow} />}
      </Form>
    </WelcomePage>
  );
}
