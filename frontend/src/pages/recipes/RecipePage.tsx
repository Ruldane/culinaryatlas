import { Link, useParams } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { CountryPlate } from '@/features/atlas/CountryPlate';
import { IngredientList } from '@/features/recipes/IngredientList';
import { Credits, OriginLabel } from '@/features/recipes/Provenance';
import { formatDuration } from '@/features/recipes/quantity';
import { RecipeFacts } from '@/features/recipes/RecipeFacts';
import { ScaleControl } from '@/features/recipes/ScaleControl';
import { useScale } from '@/features/recipes/scaling';
import { useRecipe } from '@/features/recipes/useRecipe';
import { t } from '@/i18n';
import { ApiFailure, type RecipeDetail } from '@/lib/api';

import styles from './RecipePage.module.css';

export function RecipePage() {
  const { slug = '' } = useParams();
  const { data: recipe, error } = useRecipe(slug);
  if (error instanceof ApiFailure && error.status === 404) {
    return <Notice title={t('recipe.missing.title')} text={t('recipe.missing.text')} />;
  }
  if (error) return <Notice title={t('error.title')} text={describeProblem(error)} />;
  if (!recipe) return <Waiting />;
  return <Recipe key={recipe.slug} recipe={recipe} />;
}

function Recipe({ recipe }: { recipe: RecipeDetail }) {
  const { servings, factor, search, setScale } = useScale(recipe.servings);
  return (
    <article className={styles.recipe}>
      <PageTitle>{recipe.title}</PageTitle>
      <header className={styles.hero}>
        <div className={styles.words}>
          <h1>{recipe.title}</h1>
          <p className={styles.places}>
            {[...recipe.countries, ...recipe.terms].map(({ name }) => name).join(', ')}
          </p>
          <p className={styles.description}>{recipe.description}</p>
          <RecipeFacts recipe={recipe} />
          <OriginLabel recipe={recipe} />
          <Link className="button" to={{ pathname: `/recipes/${recipe.slug}/cook`, search }}>
            {t('cook.start')}
          </Link>
        </div>
        <CountryPlate
          className={styles.plate}
          country={recipe.countries[0]?.code}
          seed={recipe.slug}
        />
      </header>
      <div className={styles.body}>
        <section className={styles.ingredients} aria-labelledby="ingredients-title">
          <h2 id="ingredients-title">{t('recipe.ingredients')}</h2>
          <ScaleControl
            written={recipe.servings}
            servings={servings}
            factor={factor}
            onChange={setScale}
          />
          <IngredientList items={recipe.ingredients} factor={factor} />
        </section>
        <section aria-labelledby="method-title">
          <h2 id="method-title">{t('recipe.method')}</h2>
          <ol className={styles.method}>
            {recipe.steps.map((step) => (
              <li key={step.instruction}>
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
