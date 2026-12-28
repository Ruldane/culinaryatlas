import { Link, useParams } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { Comments } from '@/features/community/Comments';
import { KeepRecipe } from '@/features/library/KeepRecipe';
import { PlanRecipe } from '@/features/planning/PlanRecipe';
import { RecipeArticle } from '@/features/recipes/RecipeArticle';
import { useRecipe } from '@/features/recipes/useRecipe';
import { RecipeTools } from '@/features/studio/RecipeTools';
import { t } from '@/i18n';
import { ApiFailure } from '@/lib/api';

export function RecipePage() {
  const { slug = '' } = useParams();
  const { data: recipe, error } = useRecipe(slug);
  if (error instanceof ApiFailure && error.status === 404) {
    return <Notice title={t('recipe.missing.title')} text={t('recipe.missing.text')} />;
  }
  if (error) return <Notice title={t('error.title')} text={describeProblem(error)} />;
  if (!recipe) return <Waiting />;
  return (
    <>
      <PageTitle>{recipe.title}</PageTitle>
      <RecipeArticle
        key={recipe.slug}
        recipe={recipe}
        actions={(search) => (
          <>
            <Link className="button" to={{ pathname: `/recipes/${recipe.slug}/cook`, search }}>
              {t('cook.start')}
            </Link>
            <KeepRecipe slug={recipe.slug} />
            <PlanRecipe recipe={recipe} />
            <Link to={`/assistant?recipe=${recipe.slug}`}>{t('assistant.adapt')}</Link>
          </>
        )}
      />
      <Comments slug={recipe.slug} />
      <RecipeTools recipe={recipe} />
    </>
  );
}
