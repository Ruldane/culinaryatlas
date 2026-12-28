import { useState } from 'react';
import { Link } from 'react-router';

import { Form } from '@/components/forms/Form';
import { FormPage } from '@/components/forms/FormPage';
import { Notice } from '@/components/ui/Notice';
import { ProofFields } from '@/features/accounts/ProofFields';
import { RequireUser } from '@/features/accounts/RequireUser';
import { useForgetSession } from '@/features/accounts/useSession';
import { t } from '@/i18n';
import { dataOf, deleteMyAccount, exportMyData, type Me } from '@/lib/api';
import { saveFile } from '@/lib/download';

import styles from './SecurityPage.module.css';

export function DataPage() {
  const [gone, setGone] = useState(false);
  // Before the question of who is there: the answer is now nobody.
  if (gone) {
    return (
      <Notice title={t('data.gone.title')} text={t('data.gone.text')}>
        <Link to="/">{t('notFound.home')}</Link>
      </Notice>
    );
  }
  return (
    <RequireUser>
      {(user) => (
        <Data
          user={user}
          onGone={() => {
            setGone(true);
          }}
        />
      )}
    </RequireUser>
  );
}

function Data({ user, onGone }: { user: Me; onGone: () => void }) {
  const forget = useForgetSession();
  return (
    <FormPage title={t('data.title')} text={t('data.text')}>
      <section aria-labelledby="export-title" className={styles.steps}>
        <h2 id="export-title">{t('data.export.title')}</h2>
        <p>{t('data.export.text')}</p>
        <Form
          submitLabel={t('data.export')}
          success={t('data.export.done')}
          onSubmit={async () => {
            const data = await dataOf(exportMyData());
            saveFile('culinary-atlas.json', JSON.stringify(data, null, 2), 'application/json');
          }}
        />
      </section>
      <section aria-labelledby="delete-title" className={styles.steps}>
        <h2 id="delete-title">{t('data.delete.title')}</h2>
        <p>{t('data.delete.text')}</p>
        <details>
          <summary>{t('data.delete.open')}</summary>
          <Form
            submitLabel={t('data.delete')}
            onSubmit={async ({ password = '', code = '' }) => {
              await dataOf(deleteMyAccount({ body: { password, code } }));
              onGone();
              forget();
            }}
          >
            <ProofFields user={user} />
          </Form>
        </details>
      </section>
    </FormPage>
  );
}
