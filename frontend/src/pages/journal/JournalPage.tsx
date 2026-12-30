import { useState } from 'react';
import { Link } from 'react-router';

import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { MealFields, readMeal } from '@/features/journal/MealFields';
import { useChangeMeal, useDeleteMeal, useJournal } from '@/features/journal/useJournal';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { RecipePlate } from '@/features/recipes/RecipePlate';
import { EmptyPlate } from '@/features/pictures/EmptyPlate';
import { formatDate, t } from '@/i18n';
import type { JournalEntry } from '@/lib/api';

import styles from './journal.module.css';

export function JournalPage() {
  return <RequireUser>{() => <Journal />}</RequireUser>;
}

function Journal() {
  const { data, error, hasNextPage, isFetchingNextPage, fetchNextPage } = useJournal();
  const meals = data?.pages.flatMap((page) => page.items);
  return (
    <ToolPage
      tool="journal"
      title={t('journal.title')}
      actions={<Link to="/passport">{t('journal.done.passport')}</Link>}
      className={styles.page}
    >
      {error && <p role="alert">{describeProblem(error)}</p>}
      {!meals && !error && <Waiting />}
      {meals?.length === 0 && (
        <EmptyPlate foods={['egg', 'chili', 'fish', 'corn']}>
          <p>
            {t('journal.empty')} <Link to="/recipes">{t('basket.find')}</Link>
          </p>
        </EmptyPlate>
      )}
      {meals && (
        <ol className={styles.meals}>
          {meals.map((meal) => (
            <Meal key={meal.id} meal={meal} />
          ))}
        </ol>
      )}
      {hasNextPage && (
        <p>
          <Button
            aria-disabled={isFetchingNextPage}
            onClick={() => {
              if (!isFetchingNextPage) void fetchNextPage();
            }}
          >
            {t('journal.more')}
          </Button>
        </p>
      )}
    </ToolPage>
  );
}

function Meal({ meal }: { meal: JournalEntry }) {
  const [changing, setChanging] = useState(false);
  const change = useChangeMeal(meal.id);
  const remove = useDeleteMeal(meal.id);
  const { recipe, rating } = meal;
  return (
    <li>
      {recipe && <RecipePlate recipe={recipe} size="small" className={styles.plate} />}
      <div className={styles.meal}>
        <time dateTime={meal.cooked_on}>{formatDate(meal.cooked_on)}</time>
        <h2>{recipe ? <Link to={`/recipes/${recipe.slug}`}>{meal.title}</Link> : meal.title}</h2>
        {!recipe && <small>{t('journal.gone')}</small>}
        {rating !== null && (
          <p className={styles.stars} role="img" aria-label={t('journal.stars', { rating })}>
            {'★'.repeat(rating)}
            {'☆'.repeat(5 - rating)}
          </p>
        )}
        {meal.note && <p>{meal.note}</p>}
        {meal.next_time && (
          <p>
            <strong>{t('journal.before.next', { text: meal.next_time })}</strong>
          </p>
        )}
        {changing && (
          <Form
            submitLabel={t('journal.save')}
            onSubmit={async (values) => {
              await change.mutateAsync(readMeal(values));
              setChanging(false);
            }}
          >
            <MealFields meal={meal} />
          </Form>
        )}
        <div className={styles.tools}>
          {!changing && (
            <Button
              variant="secondary"
              onClick={() => {
                setChanging(true);
              }}
            >
              {t('journal.change')}
            </Button>
          )}
          <ConfirmButton
            label={t('journal.delete')}
            question={t('journal.delete.question')}
            confirmLabel={t('journal.delete.yes')}
            onConfirm={() => {
              remove.mutate(undefined);
            }}
          />
        </div>
        {remove.error && <p role="alert">{describeProblem(remove.error)}</p>}
      </div>
    </li>
  );
}
