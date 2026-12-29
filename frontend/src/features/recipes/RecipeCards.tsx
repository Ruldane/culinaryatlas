import { Link } from 'react-router';

import { PushToBasket } from '@/features/basket/PushToBasket';
import { leavePlate } from '@/features/pictures/plateFlight';
import { nameCountry, t } from '@/i18n';
import type { RecipeSummary } from '@/lib/api';

import { describeTime } from './describeTime';
import styles from './RecipeCards.module.css';
import { RecipePlate } from './RecipePlate';

interface RecipeCardsProps {
  recipes: RecipeSummary[];
  /** Level of the titles: one below the title of the section around them. */
  heading: 'h2' | 'h3' | 'h4';
}

/** Recipes to choose with the eyes: a large plate, a short name and three facts. */
export function RecipeCards({ recipes, heading: Heading }: RecipeCardsProps) {
  return (
    <ul className={styles.cards}>
      {recipes.map((recipe) => {
        // "Tonkatsu, breaded pork cutlet": the name first, then what it is.
        const [name = '', ...rest] = recipe.title.split(', ');
        return (
          <li key={recipe.slug} data-reveal="">
            <RecipePlate recipe={recipe} size="medium" className={styles.plate} />
            <Heading>
              <Link
                to={`/recipes/${recipe.slug}`}
                aria-label={recipe.title}
                onClick={({ currentTarget }) => {
                  leavePlate(recipe.slug, currentTarget.closest('li')?.querySelector('svg'));
                }}
              >
                {name}
              </Link>
            </Heading>
            <p className={styles.about}>{rest.length > 0 ? rest.join(', ') : recipe.description}</p>
            <ul className={styles.facts}>
              {recipe.total_minutes !== null && <li>{describeTime(recipe)}</li>}
              {recipe.difficulty && <li>{t(`recipe.difficulty.${recipe.difficulty}`)}</li>}
              {recipe.countries.length > 0 && (
                <li>{recipe.countries.map(nameCountry).join(', ')}</li>
              )}
            </ul>
            {recipe.origin === 'ai' && (
              <p className={styles.origin}>{t('recipe.origin.ai.short')}</p>
            )}
            <div className={styles.basket}>
              <PushToBasket
                small
                item={{ slug: recipe.slug, title: recipe.title, servings: null }}
              />
            </div>
          </li>
        );
      })}
    </ul>
  );
}
