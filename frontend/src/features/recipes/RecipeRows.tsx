import type { ReactNode } from 'react';
import { Link } from 'react-router';

import { PushToBasket } from '@/features/basket/PushToBasket';
import { leavePlate } from '@/features/pictures/plateFlight';
import { nameCountry, t } from '@/i18n';
import type { RecipeSummary } from '@/lib/api';

import { formatMinutes } from './quantity';
import { RecipePlate } from './RecipePlate';
import styles from './RecipeRows.module.css';

interface RecipeRowsProps {
  recipes: RecipeSummary[];
  /** Level of the titles: one below the title of the section around them. */
  heading?: 'h2' | 'h3';
  /** What can be done with each line. */
  action?: (recipe: RecipeSummary) => ReactNode;
}

/** Recipes as the lines of a menu. */
export function RecipeRows(props: RecipeRowsProps) {
  const { recipes, heading: Heading = 'h3', action } = props;
  return (
    <ul className={styles.rows}>
      {recipes.map((recipe) => (
        <li key={recipe.slug} data-reveal="">
          <RecipePlate recipe={recipe} size="small" className={styles.plate} />
          <div className={styles.words}>
            <Heading>
              <Link
                to={`/recipes/${recipe.slug}`}
                onClick={({ currentTarget }) => {
                  leavePlate(recipe.slug, currentTarget.closest('li')?.querySelector('svg'));
                }}
              >
                {recipe.title}
              </Link>
            </Heading>
            <p>{recipe.description}</p>
            {action?.(recipe)}
            <PushToBasket small item={{ slug: recipe.slug, title: recipe.title, servings: null }} />
          </div>
          <p className={styles.facts}>
            <span>{recipe.countries.map(nameCountry).join(', ')}</span>
            {recipe.total_minutes !== null && <span>{formatMinutes(recipe.total_minutes)}</span>}
            {recipe.origin === 'ai' && <span>{t('recipe.origin.ai.short')}</span>}
          </p>
        </li>
      ))}
    </ul>
  );
}
