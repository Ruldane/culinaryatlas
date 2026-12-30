import { t } from '@/i18n';
import type { RecipeDetail } from '@/lib/api';

import { describeTime } from './describeTime';
import { formatMinutes } from '@/i18n/quantity';
import styles from './RecipeFacts.module.css';

/** Servings, difficulty and time. What an AI estimated says so. An unknown fact takes no place. */
export function RecipeFacts({ recipe }: { recipe: RecipeDetail }) {
  const { prep_minutes: prep, cook_minutes: cook, total_minutes: total, estimated } = recipe;
  const mark = (fact: (typeof estimated)[number]) =>
    estimated.includes(fact) && <small>{t('recipe.estimated')}</small>;
  return (
    <dl className={styles.facts}>
      {recipe.servings !== null && (
        <div>
          <dt>{t('recipe.servings')}</dt>
          <dd>
            {recipe.servings}
            {mark('servings')}
          </dd>
        </div>
      )}
      {recipe.difficulty && (
        <div>
          <dt>{t('recipe.difficulty')}</dt>
          <dd>
            {t(`recipe.difficulty.${recipe.difficulty}`)}
            {mark('difficulty')}
          </dd>
        </div>
      )}
      {total !== null && (
        <div>
          <dt>{t('recipe.time')}</dt>
          <dd>
            {describeTime(recipe)}
            {prep !== null && cook !== null && (
              <small>
                {t('recipe.time.detail', { prep: formatMinutes(prep), cook: formatMinutes(cook) })}
              </small>
            )}
            {mark('time')}
          </dd>
        </div>
      )}
    </dl>
  );
}
