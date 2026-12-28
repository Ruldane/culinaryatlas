import { useQuery, useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { RequireUser } from '@/features/accounts/RequireUser';
import { useCountries } from '@/features/atlas/useAtlas';
import { hasMessage, t } from '@/i18n';
import { dataOf, type ImportedPage, listImports, requestImports } from '@/lib/api';
import studio from '@/pages/studio/studio.module.css';

const QUERY_KEY = ['imports'];

export function ImportsPage() {
  return <RequireUser administrator>{() => <Imports />}</RequireUser>;
}

/** Ask for pages, then see which ones became recipes to approve. */
function Imports() {
  const queries = useQueryClient();
  const countries = useCountries();
  const list = useQuery({
    queryKey: QUERY_KEY,
    queryFn: async ({ signal }) => (await dataOf(listImports({ signal }))).items,
    refetchInterval: ({ state }) =>
      state.data?.some(({ status }) => status === 'waiting') ? 3000 : false,
  });
  const names = countries.data?.map(({ code, name }) => [code, name] as const) ?? [];
  return (
    <FormPage title={t('imports.title')} text={t('imports.text')}>
      <Form
        submitLabel={t('imports.submit')}
        success={t('imports.success')}
        onSubmit={async ({ pages = '', country = '' }) => {
          const titles = pages.split('\n').filter((line) => line.trim());
          const { items } = await dataOf(requestImports({ body: { pages: titles, country } }));
          queries.setQueryData(QUERY_KEY, items);
        }}
      >
        <Field
          name="pages"
          label={t('imports.pages')}
          hint={t('imports.pages.hint')}
          lines={5}
          required
        />
        <Field
          name="country"
          label={t('imports.country')}
          choices={[['', t('places.choose')], ...names]}
          required
        />
      </Form>
      <section aria-labelledby="imports-title">
        <h2 id="imports-title">{t('imports.list')}</h2>
        {list.error && <p role="alert">{describeProblem(list.error)}</p>}
        {list.data?.length === 0 && <p>{t('imports.empty')}</p>}
        <ul className={studio.recipes}>
          {list.data?.map((item) => (
            <ImportRow key={item.id} item={item} />
          ))}
        </ul>
      </section>
    </FormPage>
  );
}

function ImportRow({ item }: { item: ImportedPage }) {
  const reason = `imports.reason.${item.reason ?? ''}`;
  return (
    <li>
      <span className={studio.name}>{item.page.replace(/^Cookbook:/, '')}</span>
      <span className={studio.status}>{t(`imports.status.${item.status}`)}</span>
      {hasMessage(reason) && <small>{t(reason)}</small>}
      {item.in_review && item.recipe_id && (
        <Link to={`/admin/reviews/${item.recipe_id}`}>{t('imports.read')}</Link>
      )}
    </li>
  );
}
