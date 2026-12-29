import { Link, useNavigate } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { useRefreshPlanning, useShoppingLists } from '@/features/planning/usePlanning';
import { HowItWorks } from '@/features/help/HowItWorks';
import { t } from '@/i18n';
import { createShoppingList, dataOf } from '@/lib/api';

import styles from './planning.module.css';

export function ShoppingPage() {
  return <RequireUser>{() => <Lists />}</RequireUser>;
}

function Lists() {
  const { data: lists, error } = useShoppingLists();
  const navigate = useNavigate();
  const refresh = useRefreshPlanning();
  return (
    <div className={styles.page}>
      <PageTitle>{t('shopping.title')}</PageTitle>
      <h1>{t('shopping.title')}</h1>
      <HowItWorks tool="shopping" />
      {error && <p role="alert">{describeProblem(error)}</p>}
      {!lists && !error && <Waiting />}
      {lists?.length === 0 && (
        <p>
          {t('shopping.none')} <Link to="/plan">{t('plan.title')}</Link>
        </p>
      )}
      {lists && lists.length > 0 && (
        <ul className={styles.lines}>
          {lists.map(({ id, name, left }) => (
            <li key={id} className={styles.line}>
              <Link to={`/shopping/${id}`}>{name}</Link>
              <small>{left > 0 ? t('shopping.left', { count: left }) : t('shopping.done')}</small>
            </li>
          ))}
        </ul>
      )}
      <section className={styles.manage} aria-labelledby="create-title">
        <h2 id="create-title">{t('shopping.create')}</h2>
        <Form
          submitLabel={t('shopping.create')}
          onSubmit={async ({ name = '' }) => {
            const { id } = await dataOf(createShoppingList({ body: { name } }));
            await refresh();
            await navigate(`/shopping/${id}`);
          }}
        >
          <Field
            name="name"
            label={t('shopping.name')}
            maxLength={80}
            required
            autoComplete="off"
          />
        </Form>
      </section>
    </div>
  );
}
