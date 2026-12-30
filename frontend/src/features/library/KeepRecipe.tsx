import { Link, useLocation } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { useCurrentUser } from '@/features/accounts/useSession';
import { t } from '@/i18n';
import { createCollection, dataOf } from '@/lib/api';

import styles from './KeepRecipe.module.css';
import { useKept, useSetCollected, useSetFavorite } from './useLibrary';

/** Keep a recipe as a favorite, or in collections. */
export function KeepRecipe({ slug }: { slug: string }) {
  const user = useCurrentUser();
  const { pathname } = useLocation();
  if (user === undefined) return null;
  if (user === null) {
    return (
      <Link className={styles.invite} to="/sign-in" state={{ from: pathname }}>
        {t('keep.signIn')}
      </Link>
    );
  }
  return <KeepControls slug={slug} />;
}

function KeepControls({ slug }: { slug: string }) {
  const { data: kept } = useKept(slug);
  const favorite = useSetFavorite(slug);
  const collected = useSetCollected(slug);
  const problem = favorite.error ?? collected.error;
  if (!kept) return null;
  return (
    <div className={styles.keep}>
      <Button
        variant="secondary"
        className={styles.favorite}
        aria-pressed={kept.favorite}
        onClick={() => {
          favorite.mutate(!kept.favorite);
        }}
      >
        <span aria-hidden="true">{kept.favorite ? '★' : '☆'}</span> {t('keep.favorite')}
      </Button>
      <details className={styles.collections}>
        <summary>{t('keep.collections')}</summary>
        <div className={styles.panel}>
          {kept.collections.map(({ id, name, contains }) => (
            <label key={id}>
              <input
                type="checkbox"
                checked={contains}
                onChange={() => {
                  collected.mutate({ id, contains: !contains });
                }}
              />
              {name}
            </label>
          ))}
          <Form
            // A new form for the next name.
            key={kept.collections.length}
            submitLabel={t('keep.create')}
            onSubmit={async ({ name = '' }) => {
              const { id } = await dataOf(createCollection({ body: { name } }));
              await collected.mutateAsync({ id, contains: true });
            }}
          >
            <Field name="name" label={t('keep.name')} maxLength={80} required autoComplete="off" />
          </Form>
        </div>
      </details>
      {problem && <p role="alert">{describeProblem(problem)}</p>}
    </div>
  );
}
