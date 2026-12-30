import { useMutation } from '@tanstack/react-query';
import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { t } from '@/i18n';
import { dataOf, type KitchenHelp, saveKeptRecipe } from '@/lib/api';

import styles from './kitchenHelp.module.css';
import { SafetyNotes } from './SafetyNotes';

/** What the model read, with its doubts and the words as they were. */
export function KeptRecipe({ help }: { help: KitchenHelp }) {
  const save = useMutation({
    mutationFn: () => dataOf(saveKeptRecipe({ path: { request_id: help.id } })),
  });
  if (!help.kept) return null;
  const { recipe, doubts, original, notes } = help.kept;
  const savedId = save.data?.recipe_id ?? help.saved_recipe_id;
  return (
    <article className={styles.card} aria-labelledby="kept-title">
      <h2 id="kept-title">{recipe.title}</h2>
      <p>{recipe.description}</p>
      <p>
        <strong>{t('family.review')}</strong>
      </p>
      <SafetyNotes notes={notes} />
      {doubts.length > 0 && (
        <section className={styles.doubts}>
          <h3>{t('family.doubts')}</h3>
          <ul>
            {doubts.map((doubt) => (
              <li key={doubt}>{doubt}</li>
            ))}
          </ul>
        </section>
      )}
      <h3>{t('recipe.ingredients')}</h3>
      <ul>
        {recipe.ingredients?.map(({ quantity, unit, name, note }, index) => (
          <li key={`${String(index)} ${name ?? ''}`}>
            {[quantity, unit, name].filter(Boolean).join(' ')}
            {note && `, ${note}`}
          </li>
        ))}
      </ul>
      <h3>{t('recipe.method')}</h3>
      <ol>
        {recipe.steps?.map(({ instruction }, index) => (
          <li key={`${String(index)} ${instruction ?? ''}`}>{instruction}</li>
        ))}
      </ol>
      {original && (
        <details>
          <summary>{t('family.original')}</summary>
          <blockquote>{original}</blockquote>
        </details>
      )}
      {savedId ? (
        <p role="status">
          {t('family.saved')} <Link to={`/studio/${savedId}`}>{t('family.open')}</Link>
        </p>
      ) : (
        <Button
          aria-disabled={save.isPending}
          onClick={() => {
            if (!save.isPending) save.mutate();
          }}
        >
          {t('family.save')}
        </Button>
      )}
      {save.error && <p role="alert">{describeProblem(save.error)}</p>}
    </article>
  );
}
