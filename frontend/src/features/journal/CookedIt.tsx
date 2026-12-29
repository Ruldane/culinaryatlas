import { Link } from 'react-router';

import { Form } from '@/components/forms/Form';
import { useCurrentUser } from '@/features/accounts/useSession';
import { formatDate, t } from '@/i18n';

import styles from './journal.module.css';
import { MealFields, readMeal } from './MealFields';
import { useAddMeal, useJournal } from './useJournal';

/** Write in the journal that this recipe was cooked. The last time is recalled. */
export function CookedIt({ slug }: { slug: string }) {
  const user = useCurrentUser();
  const [last] = useJournal(slug).data?.pages[0]?.items ?? [];
  const add = useAddMeal();
  if (!user) return null;
  return (
    <div className={styles.cooked}>
      {last && (
        <p className={styles.before}>
          {t('journal.before', { date: formatDate(last.cooked_on) })}{' '}
          {last.next_time && <strong>{t('journal.before.next', { text: last.next_time })}</strong>}
        </p>
      )}
      <details>
        <summary>{t('journal.cooked')}</summary>
        <Form
          submitLabel={t('journal.submit')}
          onSubmit={(values) => add.mutateAsync({ slug, ...readMeal(values) })}
        >
          <MealFields />
        </Form>
        <p role="status">
          {add.isSuccess && (
            <>
              {t('journal.done')} <Link to="/journal">{t('journal.done.see')}</Link>{' '}
              <Link to="/passport">{t('journal.done.passport')}</Link>
            </>
          )}
        </p>
      </details>
    </div>
  );
}
