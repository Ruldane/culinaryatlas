import type { ReactNode } from 'react';

import { usePreferences } from '@/features/household/usePreferences';
import { t } from '@/i18n';
import type { RecipeDetail } from '@/lib/api';

import { Contains } from './Contains';
import { IngredientList } from './IngredientList';
import { Credits, OriginLabel } from './Provenance';
import { formatDuration } from './quantity';
import styles from './RecipeArticle.module.css';
import { RecipeFacts } from './RecipeFacts';
import { RecipePlate } from './RecipePlate';
import { ScaleControl } from './ScaleControl';
import { useScale } from './scaling';

interface RecipeArticleProps {
  recipe: RecipeDetail;
  /** What the reader can do. It receives the part of the address that holds the servings. */
  actions?: (search: string) => ReactNode;
}

/** A whole recipe: for readers, and for a cook or an administrator before publication. */
export function RecipeArticle({ recipe, actions }: RecipeArticleProps) {
  const { servings, factor, search, setScale } = useScale(recipe.servings);
  const { data: preferences } = usePreferences();
  return (
    <article className={styles.recipe}>
      <header className={styles.hero}>
        <div className={styles.words}>
          <h1>{recipe.title || t('studio.untitled')}</h1>
          <p className={styles.places}>
            {[...recipe.countries, ...recipe.terms].map(({ name }) => name).join(', ')}
          </p>
          <p className={styles.description}>{recipe.description}</p>
          <RecipeFacts recipe={recipe} />
          <OriginLabel recipe={recipe} />
          {actions?.(search)}
        </div>
        <RecipePlate recipe={recipe} size="large" className={styles.plate} />
      </header>
      <div className={styles.body}>
        <section className={styles.ingredients} aria-labelledby="ingredients-title">
          <h2 id="ingredients-title">{t('recipe.ingredients')}</h2>
          <ScaleControl
            written={recipe.servings}
            servings={servings}
            factor={factor}
            household={preferences?.household_size}
            onChange={setScale}
          />
          <IngredientList items={recipe.ingredients} factor={factor} />
          <Contains recipe={recipe} />
        </section>
        <section aria-labelledby="method-title">
          <h2 id="method-title">{t('recipe.method')}</h2>
          <ol className={styles.method}>
            {recipe.steps.map((step, position) => (
              <li key={`${String(position)} ${step.instruction}`}>
                <p>{step.instruction}</p>
                {step.duration_seconds !== null && (
                  <small>{t('timer.set', { time: formatDuration(step.duration_seconds) })}</small>
                )}
              </li>
            ))}
          </ol>
        </section>
      </div>
      <Credits recipe={recipe} />
    </article>
  );
}
