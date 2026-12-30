import { Link, useNavigate } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { Waiting } from '@/components/ui/Waiting';
import { Panel } from '@/components/ui/Panel';
import { RequireUser } from '@/features/accounts/RequireUser';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { useRefreshPlanning, useShoppingLists } from '@/features/planning/usePlanning';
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
    <ToolPage tool="shopping" title={t('shopping.title')} className={styles.page}>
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
      <Panel>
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
      </Panel>
    </ToolPage>
  );
}
