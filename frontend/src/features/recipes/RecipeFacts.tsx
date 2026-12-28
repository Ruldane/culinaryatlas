import { t } from '@/i18n';
import type { RecipeDetail } from '@/lib/api';

import { formatMinutes } from './quantity';
import styles from './RecipeFacts.module.css';

/** Servings, difficulty and time. What the recipe does not say is said to be missing. */
export function RecipeFacts({ recipe }: { recipe: RecipeDetail }) {
  const { prep_minutes: prep, cook_minutes: cook, total_minutes: total } = recipe;
  return (
    <dl className={styles.facts}>
      <div>
        <dt>{t('recipe.servings')}</dt>
        <dd>{recipe.servings ?? t('recipe.servings.unknown')}</dd>
      </div>
      {recipe.difficulty && (
        <div>
          <dt>{t('recipe.difficulty')}</dt>
          <dd>{t(`recipe.difficulty.${recipe.difficulty}`)}</dd>
        </div>
      )}
      <div>
        <dt>{t('recipe.time')}</dt>
        <dd>
          {total === null ? t('recipe.time.unknown') : formatMinutes(total)}
          {prep !== null && cook !== null && (
            <small>
              {t('recipe.time.detail', { prep: formatMinutes(prep), cook: formatMinutes(cook) })}
            </small>
          )}
        </dd>
      </div>
    </dl>
  );
}
