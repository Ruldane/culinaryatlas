import { useInfiniteQuery, useMutation } from '@tanstack/react-query';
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
import { collectionKey, useRefreshLibrary } from '@/features/library/useLibrary';
import { RecipeRows } from '@/features/recipes/RecipeRows';
import { t } from '@/i18n';
import {
  dataOf,
  deleteCollection,
  getCollection,
  removeFromCollection,
  renameCollection,
} from '@/lib/api';

import styles from './library.module.css';
import { MoreButton } from '@/components/ui/MoreButton';

export function CollectionPage() {
  return <RequireUser>{() => <Collection />}</RequireUser>;
}

function Collection() {
  const { id = '' } = useParams();
  const path = { collection_id: id };
  const navigate = useNavigate();
  const refresh = useRefreshLibrary();
  const query = useInfiniteQuery({
    queryKey: collectionKey(id),
    queryFn: ({ signal, pageParam }) =>
      dataOf(getCollection({ path, query: { cursor: pageParam }, signal })),
    initialPageParam: undefined as string | undefined,
    getNextPageParam: (last) => last.next_cursor ?? undefined,
  });
  const remove = useMutation({
    mutationFn: () => dataOf(deleteCollection({ path })),
    onSuccess: async () => {
      await navigate('/saved');
      await refresh();
    },
  });
  const takeOut = useMutation({
    mutationFn: (slug: string) => dataOf(removeFromCollection({ path: { ...path, slug } })),
    onSuccess: refresh,
  });
  const problem = remove.error ?? takeOut.error;
  const [first] = query.data?.pages ?? [];
  if (query.error) {
    return <Notice title={t('collection.missing')} text={describeProblem(query.error)} />;
  }
  if (!first) return <Waiting />;
  const recipes = query.data?.pages.flatMap((page) => page.items) ?? [];
  return (
    <Page title={first.name} className={styles.page}>
      <PageHeader title={first.name} actions={<Link to="/saved">{t('saved.title')}</Link>} />
      {problem && <p role="alert">{describeProblem(problem)}</p>}
      {recipes.length === 0 && <p>{t('collection.empty')}</p>}
      <RecipeRows
        heading="h2"
        recipes={recipes}
        action={({ slug, title }) => (
          <Button
            variant="secondary"
            aria-label={t('collection.takeOut.label', { title })}
            onClick={() => {
              takeOut.mutate(slug);
            }}
          >
            {t('collection.takeOut')}
          </Button>
        )}
      />
      <MoreButton query={query} />
      <details className={styles.manage}>
        <summary>{t('collection.manage')}</summary>
        <Form
          submitLabel={t('collection.rename')}
          success={t('account.saved')}
          onSubmit={async ({ name = '' }) => {
            await dataOf(renameCollection({ path, body: { name } }));
            await refresh();
          }}
        >
          <Field
            name="name"
            label={t('keep.name')}
            defaultValue={first.name}
            maxLength={80}
            required
          />
        </Form>
        <ConfirmButton
          label={t('collection.delete')}
          question={t('collection.delete.question')}
          confirmLabel={t('collection.delete.confirm')}
          onConfirm={() => {
            remove.mutate();
          }}
        />
      </details>
    </Page>
  );
}
