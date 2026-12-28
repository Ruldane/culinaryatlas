import { Link } from 'react-router';

import { CountryPlate } from '@/features/atlas/CountryPlate';
import { t } from '@/i18n';
import type { RecipeSummary } from '@/lib/api';

import { formatMinutes } from './quantity';
import styles from './RecipeRows.module.css';

interface RecipeRowsProps {
  recipes: RecipeSummary[];
  /** Level of the titles: one below the title of the section around them. */
  heading?: 'h2' | 'h3';
}

/** Recipes as the lines of a menu. */
export function RecipeRows({ recipes, heading: Heading = 'h3' }: RecipeRowsProps) {
  return (
    <ul className={styles.rows}>
      {recipes.map((recipe) => (
        <li key={recipe.slug}>
          <CountryPlate
            className={styles.plate}
            country={recipe.countries[0]?.code}
            seed={recipe.slug}
          />
          <div className={styles.words}>
            <Heading>
              <Link to={`/recipes/${recipe.slug}`}>{recipe.title}</Link>
            </Heading>
            <p>{recipe.description}</p>
          </div>
          <p className={styles.facts}>
            <span>{recipe.countries.map(({ name }) => name).join(', ')}</span>
            {recipe.total_minutes !== null && <span>{formatMinutes(recipe.total_minutes)}</span>}
            {recipe.origin === 'ai' && <span>{t('recipe.origin.ai.short')}</span>}
          </p>
        </li>
      ))}
    </ul>
  );
}
