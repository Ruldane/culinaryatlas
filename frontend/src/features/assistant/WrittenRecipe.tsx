import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { Contains } from '@/features/recipes/Contains';
import { IngredientList } from '@/features/recipes/IngredientList';
import { Credits, OriginLabel } from '@/features/recipes/Provenance';
import { RecipeFacts } from '@/features/recipes/RecipeFacts';
import { t } from '@/i18n';
import type { RecipeDetail, Run } from '@/lib/api';

import styles from './assistant.module.css';
import { useSaveRecipe } from './useAssistant';

interface WrittenRecipeProps {
  run: Run;
  recipe: RecipeDetail;
  changes: string[];
}

/** A recipe that a model wrote. Nobody else sees it until the person saves and sends it. */
export function WrittenRecipe({ run, recipe, changes }: WrittenRecipeProps) {
  const save = useSaveRecipe();
  const savedId = save.data?.recipe_id ?? run.saved_recipe_id;
  return (
    <article className={styles.recipe}>
      <h3>{recipe.title}</h3>
      <p>{recipe.description}</p>
      <OriginLabel recipe={recipe} />
      <RecipeFacts recipe={recipe} />
      {changes.length > 0 && (
        <section aria-label={t('assistant.changes')}>
          <h4>{t('assistant.changes')}</h4>
          <ul>
            {changes.map((change) => (
              <li key={change}>{change}</li>
            ))}
          </ul>
        </section>
      )}
      <h4>{t('recipe.ingredients')}</h4>
      <IngredientList items={recipe.ingredients} />
      <Contains recipe={recipe} />
      <h4>{t('recipe.method')}</h4>
      <ol>
        {recipe.steps.map((step, position) => (
          <li key={`${String(position)} ${step.instruction}`}>{step.instruction}</li>
        ))}
      </ol>
      {savedId ? (
        <p role="status">
          {t('assistant.saved')} <Link to={`/studio/${savedId}`}>{t('assistant.open')}</Link>
        </p>
      ) : (
        <Button
          aria-disabled={save.isPending}
          onClick={() => {
            if (!save.isPending) save.mutate(run);
          }}
        >
          {t('assistant.save')}
        </Button>
      )}
      {save.error && <p role="alert">{describeProblem(save.error)}</p>}
      <Credits recipe={recipe} />
    </article>
  );
}
