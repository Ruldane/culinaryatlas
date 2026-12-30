import { useId } from 'react';
import { Link } from 'react-router';

import { t } from '@/i18n';
import type { BatchPlan } from '@/lib/api';
import { addDays, formatDay, formatWeekday } from '@/i18n/days';

import styles from './batch.module.css';

const NOTES = {
  rice: t('batch.rice'),
  fish: t('batch.fish'),
  crisp: t('batch.crisp'),
  freezer: t('batch.freezes'),
} as const;

interface BatchWeekProps {
  plan: BatchPlan;
  cookedOn: string;
  /** All the days, once one of them has changed. Without it, the days stay as they are. */
  onMove?: (days: string[]) => void;
}

/** The pots of one day, then a box for each meal. */
export function BatchWeek({ plan: { dishes, meals }, cookedOn, onMove }: BatchWeekProps) {
  const id = useId();
  const frozen = meals.some(({ kept }) => kept === 'freezer');
  const notes = [...new Set(dishes.flatMap((dish) => dish.notes))].filter(
    (note) => note !== 'freezer' || frozen,
  );
  return (
    <section aria-labelledby={id} className={styles.week}>
      <h2 id={id}>
        {t('batch.pots', { day: `${formatWeekday(cookedOn)} ${formatDay(cookedOn)}` })}
      </h2>
      <ul className={styles.pots}>
        {dishes.map(({ recipe, servings }) => (
          <li key={recipe.slug}>
            <Link to={`/recipes/${recipe.slug}?servings=${String(servings)}`}>
              {t('batch.pot', { title: recipe.title, servings })}
            </Link>
          </li>
        ))}
      </ul>
      <h3>{t('batch.week')}</h3>
      <ol className={styles.boxes}>
        {meals.map(({ day, title, kept }, index) => (
          <li key={index} data-kept={kept ?? 'now'}>
            <strong>
              {formatWeekday(day)} <small>{formatDay(day)}</small>
            </strong>
            <span>{title}</span>
            <small>{t(`batch.${kept ?? 'now'}`)}</small>
            {onMove && (
              <input
                type="date"
                aria-label={`${t('batch.move')}, ${title}`}
                value={day}
                min={cookedOn}
                max={addDays(cookedOn, 28)}
                onChange={({ target }) => {
                  // An empty or half written date is not a choice yet.
                  if (target.value) onMove(meals.map((meal) => meal.day).with(index, target.value));
                }}
              />
            )}
          </li>
        ))}
      </ol>
      <h3>{t('batch.care')}</h3>
      <ul className={styles.care}>
        {notes.map((note) => (
          <li key={note}>
            <strong>{NOTES[note]}</strong>
          </li>
        ))}
        <li>{t('batch.care.cool')}</li>
        <li>{t('batch.care.warm')}</li>
        {frozen && <li>{t('batch.care.thaw')}</li>}
        <li>{t('batch.care.fragile')}</li>
      </ul>
      <p>
        <small>{t('batch.care.source')}</small>
      </p>
    </section>
  );
}
