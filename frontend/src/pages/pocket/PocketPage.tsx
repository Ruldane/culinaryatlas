import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { Panel } from '@/components/ui/Panel';
import { RequireUser } from '@/features/accounts/RequireUser';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { useInstall } from '@/features/pocket/useInstall';
import { t } from '@/i18n';
import { dataOf, getMealPlan, getRecipe, getShoppingList, listShoppingLists } from '@/lib/api';
import { addDays, today } from '@/i18n/days';
import { canKeep, forgetKept, listKept } from '@/lib/pocket';

import styles from './pocket.module.css';

export function PocketPage() {
  return <RequireUser>{() => <Pocket />}</RequireUser>;
}

function Pocket() {
  return (
    <ToolPage
      tool="pocket"
      title={t('pocket.title')}
      text={t('pocket.text')}
      aside={<Link to="/shopping">{t('shopping.title')}</Link>}
    >
      <Panel>
        <Install />
        {canKeep() ? <Kept /> : <p>{t('pocket.cannot')}</p>}
      </Panel>
    </ToolPage>
  );
}

function Install() {
  const install = useInstall();
  return (
    <section className={styles.part} aria-labelledby="install-title">
      <h2 id="install-title">{t('pocket.install')}</h2>
      {install ? (
        <Button onClick={() => void install()}>{t('pocket.install.now')}</Button>
      ) : (
        <ul>
          <li>{t('pocket.install.iphone')}</li>
          <li>{t('pocket.install.android')}</li>
          <li>{t('pocket.install.computer')}</li>
        </ul>
      )}
    </section>
  );
}

/** Opening them is enough: the device keeps what passes. */
async function keepTheWeek(): Promise<number> {
  const period = { start: today(), end: addDays(today(), 6) };
  const { items: meals } = await dataOf(getMealPlan({ query: period }));
  const slugs = new Set(meals.flatMap(({ recipe }) => (recipe ? [recipe.slug] : [])));
  const { items: lists } = await dataOf(listShoppingLists());
  for (const slug of slugs) await dataOf(getRecipe({ path: { slug } }));
  for (const { id } of lists) await dataOf(getShoppingList({ path: { list_id: id } }));
  return slugs.size;
}

function Kept() {
  const queries = useQueryClient();
  const queryKey = ['kept'];
  const { data: recipes } = useQuery({ queryKey, queryFn: listKept, gcTime: 0 });
  const week = useMutation({
    mutationFn: keepTheWeek,
    onSuccess: () => queries.invalidateQueries({ queryKey }),
  });
  return (
    <section className={styles.part} aria-labelledby="kept-title">
      <h2 id="kept-title">{t('pocket.kept')}</h2>
      <p>{t('pocket.kept.text')}</p>
      <div>
        <Button
          aria-disabled={week.isPending}
          onClick={() => {
            if (!week.isPending) week.mutate();
          }}
        >
          {t('pocket.week')}
        </Button>
      </div>
      {week.data !== undefined && (
        <p role="status">{t('pocket.week.done', { count: week.data })}</p>
      )}
      {week.error && <p role="alert">{describeProblem(week.error)}</p>}
      {recipes?.length === 0 && <p>{t('pocket.none')}</p>}
      {recipes && recipes.length > 0 && (
        <>
          <ul className={styles.recipes}>
            {recipes.map(({ slug, title }) => (
              <li key={slug}>
                <Link to={`/recipes/${slug}`}>{title}</Link>
              </li>
            ))}
          </ul>
          <ConfirmButton
            label={t('pocket.forget')}
            question={t('pocket.forget.question')}
            confirmLabel={t('pocket.forget.confirm')}
            onConfirm={() => {
              forgetKept();
              queries.setQueryData(queryKey, []);
            }}
          />
        </>
      )}
    </section>
  );
}
