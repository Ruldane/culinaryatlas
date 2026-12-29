import type { ReactNode } from 'react';

import { usePreferences } from '@/features/household/usePreferences';
import { moodOf } from '@/features/pictures/pictureOf';
import { t } from '@/i18n';
import type { RecipeDetail } from '@/lib/api';

import { Contains } from './Contains';
import { IngredientList } from './IngredientList';
import { MethodSteps } from './MethodSteps';
import { Credits } from './Provenance';
import styles from './RecipeArticle.module.css';
import { RecipeHero } from './RecipeHero';
import { ScaleControl } from './ScaleControl';
import { useScale } from './scaling';

interface RecipeArticleProps {
  recipe: RecipeDetail;
  /** What the reader can do, with the chosen servings and the part of the address for them. */
  actions?: (choice: { search: string; servings: number | null }) => ReactNode;
  /** The choice of measures, when there is one. */
  measures?: ReactNode;
  /** The language of the recipe itself, when it is not the one of the page. */
  lang?: string;
}

/** A whole recipe: for readers, and for a cook or an administrator before publication. */
export function RecipeArticle({ recipe, actions, measures, lang }: RecipeArticleProps) {
  const { servings, factor, search, setScale } = useScale(recipe.servings);
  const { data: preferences } = usePreferences();
  const mood = moodOf(recipe.ingredients.map(({ name }) => name));
  return (
    <article>
      <RecipeHero recipe={recipe} mood={mood} lang={lang}>
        {actions?.({ search, servings })}
      </RecipeHero>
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
          {measures}
          <IngredientList lang={lang} items={recipe.ingredients} factor={factor} bowl />
          <Contains recipe={recipe} />
        </section>
        <section aria-labelledby="method-title">
          <h2 id="method-title">{t('recipe.method')}</h2>
          <MethodSteps steps={recipe.steps} lang={lang} />
        </section>
      </div>
      <Credits recipe={recipe} />
    </article>
  );
}
