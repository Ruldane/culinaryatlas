import { useMutation } from '@tanstack/react-query';
import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router';

import { PageHeader } from '@/components/ui/PageHeader';
import { Page } from '@/components/ui/Page';
import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { Notice } from '@/components/ui/Notice';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { MeasureFields } from '@/features/planning/MeasureFields';
import { ShoppingLine } from '@/features/planning/ShoppingLine';
import { useRefreshPlanning, useShoppingList } from '@/features/planning/usePlanning';
import { readMeasure } from '@/features/recipes/units';
import { t } from '@/i18n';
import {
  addShoppingItem,
  dataOf,
  deleteShoppingList,
  putAway,
  renameShoppingList,
  type Shopping,
} from '@/lib/api';

import styles from './planning.module.css';

export function ShoppingListPage() {
  return <RequireUser>{() => <Loaded />}</RequireUser>;
}

function Loaded() {
  const { id = '' } = useParams();
  const { data, error } = useShoppingList(id);
  if (error && !data) {
    return <Notice title={t('shopping.missing')} text={describeProblem(error)} />;
  }
  if (!data) return <Waiting />;
  return <List list={data} />;
}

function List({ list }: { list: Shopping }) {
  const refresh = useRefreshPlanning();
  const path = { list_id: list.id };
  const store = useMutation({ mutationFn: () => dataOf(putAway({ path })), onSuccess: refresh });
  const [added, setAdded] = useState(0);
  const toBuy = list.items.filter((item) => item.at_home === null);
  const toCheck = list.items.filter((item) => item.at_home !== null);
  return (
    <Page title={list.name} className={styles.page}>
      <PageHeader title={list.name} actions={<Link to="/shopping">{t('shopping.title')}</Link>} />
      <section aria-labelledby="buy-title">
        <h2 id="buy-title">{t('shopping.toBuy')}</h2>
        {toBuy.length === 0 && <p>{t('shopping.toBuy.empty')}</p>}
        <ul className={styles.lines}>
          {toBuy.map((item) => (
            <ShoppingLine key={item.id} listId={list.id} item={item} />
          ))}
        </ul>
      </section>
      {list.items.some((item) => item.bought) && (
        <div>
          <Button
            aria-disabled={store.isPending}
            onClick={() => {
              if (!store.isPending) store.mutate();
            }}
          >
            {t('shopping.putAway')}
          </Button>
          {store.error && <p role="alert">{describeProblem(store.error)}</p>}
        </div>
      )}
      {toCheck.length > 0 && (
        <section aria-labelledby="check-title">
          <h2 id="check-title">{t('shopping.check')}</h2>
          <p className={styles.muted}>{t('shopping.check.text')}</p>
          <ul className={styles.lines}>
            {toCheck.map((item) => (
              <ShoppingLine key={item.id} listId={list.id} item={item} />
            ))}
          </ul>
        </section>
      )}
      <section className={styles.label} aria-labelledby="add-title">
        <h2 id="add-title">{t('shopping.add')}</h2>
        <Form
          key={added}
          submitLabel={t('shopping.add.submit')}
          onSubmit={async (values) => {
            const body = { name: values.name ?? '', ...readMeasure(values) };
            await dataOf(addShoppingItem({ path, body }));
            await refresh();
            setAdded(added + 1);
          }}
        >
          <div className={styles.fields}>
            <Field
              name="name"
              label={t('shopping.item')}
              maxLength={200}
              required
              autoComplete="off"
            />
            <MeasureFields />
          </div>
        </Form>
      </section>
      <Manage list={list} />
    </Page>
  );
}

function Manage({ list }: { list: Shopping }) {
  const navigate = useNavigate();
  const refresh = useRefreshPlanning();
  const path = { list_id: list.id };
  const remove = useMutation({
    mutationFn: () => dataOf(deleteShoppingList({ path })),
    onSuccess: async () => {
      await navigate('/shopping');
      await refresh();
    },
  });
  return (
    <details className={styles.manage}>
      <summary>{t('shopping.manage')}</summary>
      <Form
        submitLabel={t('shopping.rename')}
        success={t('shopping.renamed')}
        onSubmit={async ({ name = '' }) => {
          await dataOf(renameShoppingList({ path, body: { name } }));
          await refresh();
        }}
      >
        <Field
          name="name"
          label={t('shopping.name')}
          defaultValue={list.name}
          maxLength={80}
          required
        />
      </Form>
      {remove.error && <p role="alert">{describeProblem(remove.error)}</p>}
      <ConfirmButton
        label={t('shopping.delete')}
        question={t('shopping.delete.question')}
        confirmLabel={t('shopping.delete.confirm')}
        onConfirm={() => {
          remove.mutate();
        }}
      />
    </details>
  );
}
