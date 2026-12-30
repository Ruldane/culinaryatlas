import { Link, useParams } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { ButtonLink } from '@/components/ui/Button';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { PushToBasket } from '@/features/basket/PushToBasket';
import { Comments } from '@/features/community/Comments';
import { Cousins } from '@/features/ideas/Cousins';
import { CookedIt } from '@/features/journal/CookedIt';
import { KeepRecipe } from '@/features/library/KeepRecipe';
import { PlanRecipe } from '@/features/planning/PlanRecipe';
import { MeasureChoice } from '@/features/reading/MeasureChoice';
import { TranslationNote } from '@/features/reading/TranslationNote';
import { useReading } from '@/features/reading/useReading';
import { RecipeArticle } from '@/features/recipes/RecipeArticle';
import { useRecipe } from '@/features/recipes/useRecipe';
import { PlateCost } from '@/features/shops/PlateCost';
import { RecipeTools } from '@/features/studio/RecipeTools';
import { RecipePast } from '@/features/time/RecipePast';
import { WondersOf } from '@/features/wonders/WondersOf';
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
  return <Reader key={recipe.slug} recipe={recipe} />;
}

function Reader({ recipe: original }: { recipe: RecipeDetail }) {
  const reading = useReading(original);
  const { recipe, textLanguage, measures } = reading;
  return (
    <>
      <PageTitle>{recipe.title}</PageTitle>
      <RecipeArticle
        recipe={recipe}
        lang={textLanguage}
        measures={<MeasureChoice measures={measures} />}
        actions={({ search, servings }) => (
          <>
            <TranslationNote reading={reading} />
            <div className={styles.first}>
              <ButtonLink size="large" to={{ pathname: `/recipes/${recipe.slug}/cook`, search }}>
                {t('cook.start')}
              </ButtonLink>
              <PushToBasket
                item={{ slug: recipe.slug, title: recipe.title, servings }}
                foods={original.ingredients.map(({ name }) => name)}
              />
            </div>
            <KeepRecipe slug={recipe.slug} />
            <div className={styles.more}>
              <CookedIt slug={recipe.slug} />
              <PlanRecipe recipe={recipe} />
              <PlateCost slug={recipe.slug} servings={servings} />
              <Link to={`/little-chefs?recipe=${recipe.slug}`}>{t('chefs.link')}</Link>
              <Link to={`/book?recipe=${recipe.slug}`}>{t('book.link')}</Link>
              <Link to={`/assistant?recipe=${recipe.slug}`}>{t('assistant.adapt')}</Link>
            </div>
          </>
        )}
      />
      <WondersOf slug={recipe.slug} />
      <RecipePast slug={recipe.slug} />
      <Cousins slug={recipe.slug} />
      <Comments slug={recipe.slug} />
      <RecipeTools recipe={original} />
    </>
  );
}
