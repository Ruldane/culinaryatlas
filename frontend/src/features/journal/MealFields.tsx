import { Field } from '@/components/forms/Field';
import { t } from '@/i18n';
import type { JournalEntry } from '@/lib/api';
import { today } from '@/i18n/days';

const RATINGS = [
  ['', t('journal.rating.none')],
  ...([5, 4, 3, 2, 1] as const).map(
    (rating) => [String(rating), t(`journal.rating.${rating}`)] as const,
  ),
] as const;

/** What the journal asks about a meal. */
export function MealFields({ meal }: { meal?: JournalEntry }) {
  return (
    <>
      <Field
        name="cooked_on"
        type="date"
        label={t('journal.day')}
        defaultValue={meal?.cooked_on ?? today()}
        max={today()}
        required
      />
      <Field
        name="rating"
        label={t('journal.rating')}
        choices={RATINGS}
        defaultValue={meal?.rating ? String(meal.rating) : ''}
      />
      <Field
        name="note"
        label={t('journal.note')}
        lines={3}
        maxLength={2000}
        defaultValue={meal?.note}
      />
      <Field
        name="next_time"
        label={t('journal.next')}
        lines={2}
        maxLength={500}
        defaultValue={meal?.next_time}
      />
    </>
  );
}

export function readMeal(values: Record<string, string>) {
  const { cooked_on = '', rating, note = '', next_time = '' } = values;
  return { cooked_on, rating: rating ? Number(rating) : null, note, next_time };
}
