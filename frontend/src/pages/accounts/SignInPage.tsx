import { Link, useLocation, useNavigate } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { FormPage } from '@/components/forms/FormPage';
import { useSignIn } from '@/features/accounts/useSession';
import { t } from '@/i18n';

import styles from './accounts.module.css';

export function SignInPage() {
  const signIn = useSignIn();
  const navigate = useNavigate();
  const state = useLocation().state as { from?: string } | null;

  return (
    <FormPage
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
        onSubmit={async ({ email = '', password = '' }) => {
          await signIn(email, password);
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
      </Form>
    </FormPage>
  );
}
