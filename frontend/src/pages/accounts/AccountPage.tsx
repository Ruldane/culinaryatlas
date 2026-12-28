import { useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { FormPage } from '@/components/forms/FormPage';
import { RequireUser } from '@/features/accounts/RequireUser';
import { sessionQuery, useSignOut } from '@/features/accounts/useSession';
import { t } from '@/i18n';
import { dataOf, type Me, updateMe } from '@/lib/api';

import styles from './accounts.module.css';

export function AccountPage() {
  return <RequireUser>{(user) => <Account user={user} />}</RequireUser>;
}

function Account({ user }: { user: Me }) {
  const queries = useQueryClient();
  const signOut = useSignOut();
  return (
    <FormPage
      title={t('account.title')}
      text={t('account.text', { email: user.email })}
      aside={
        <>
          <ul className={styles.links}>
            <li>
              <Link to={`/cooks/${user.handle}`}>{t('account.public')}</Link>
            </li>
            <li>
              <Link to="/studio">{t('account.studio')}</Link>
            </li>
            {user.role === 'administrator' && (
              <>
                <li>
                  <Link to="/admin/reviews">{t('account.reviews')}</Link>
                </li>
                <li>
                  <Link to="/admin/invitations">{t('account.invitations')}</Link>
                </li>
              </>
            )}
          </ul>
          <button
            type="button"
            className="quiet"
            onClick={() => {
              signOut.mutate();
            }}
          >
            {t('account.signOut')}
          </button>
        </>
      }
    >
      <Form
        submitLabel={t('account.submit')}
        success={t('account.saved')}
        onSubmit={async ({ display_name = '', biography = '' }) => {
          await dataOf(updateMe({ body: { display_name, biography } }));
          await queries.invalidateQueries({ queryKey: sessionQuery.queryKey });
        }}
      >
        <Field
          name="display_name"
          label={t('field.display_name')}
          defaultValue={user.display_name}
          maxLength={60}
          required
        />
        <Field
          name="biography"
          label={t('field.biography')}
          hint={t('field.biography.hint')}
          defaultValue={user.biography}
          maxLength={500}
          lines={5}
        />
      </Form>
    </FormPage>
  );
}
