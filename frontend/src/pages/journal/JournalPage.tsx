import { useState } from 'react';
import { Link } from 'react-router';

import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { MealFields, readMeal } from '@/features/journal/MealFields';
import { useChangeMeal, useDeleteMeal, useJournal } from '@/features/journal/useJournal';
import { RecipePlate } from '@/features/recipes/RecipePlate';
import { EmptyPlate } from '@/features/pictures/EmptyPlate';
import { HowItWorks } from '@/features/help/HowItWorks';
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
    <div className={styles.page}>
      <PageTitle>{t('journal.title')}</PageTitle>
      <header>
        <h1>{t('journal.title')}</h1>
        <HowItWorks tool="journal" />
        <Link to="/passport">{t('journal.done.passport')}</Link>
      </header>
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
          <button
            type="button"
            aria-disabled={isFetchingNextPage}
            onClick={() => {
              if (!isFetchingNextPage) void fetchNextPage();
            }}
          >
            {t('journal.more')}
          </button>
        </p>
      )}
    </div>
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
            <button
              type="button"
              className="quiet"
              onClick={() => {
                setChanging(true);
              }}
            >
              {t('journal.change')}
            </button>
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
