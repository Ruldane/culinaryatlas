import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { useCurrentUser } from '@/features/accounts/useSession';
import { ReportForm } from '@/features/community/ReportForm';
import { t } from '@/i18n';
import { changeVisibility, dataOf, type RecipeDetail } from '@/lib/api';

import styles from './RecipeTools.module.css';
import { useStartRecipe } from './useStudio';

/** Under a public recipe: what its cook, an administrator or a reader can do with it. */
export function RecipeTools({ recipe }: { recipe: RecipeDetail }) {
  const user = useCurrentUser();
  const edit = useStartRecipe();
  const queries = useQueryClient();
  const navigate = useNavigate();
  const hide = useMutation({
    mutationFn: (note: string) =>
      dataOf(changeVisibility({ path: { slug: recipe.slug }, body: { visible: false, note } })),
    onSuccess: async () => {
      await navigate('/recipes');
      await queries.invalidateQueries();
    },
  });
  if (!user) return null;
  const administrator = user.role === 'administrator';
  const mayEdit = recipe.author ? recipe.author.handle === user.handle : administrator;
  return (
    <aside className={styles.tools} aria-label={t('tools.label')}>
      {mayEdit && (
        <Button
          variant="secondary"
          onClick={() => {
            edit.mutate(recipe.slug);
          }}
        >
          {t('tools.edit')}
        </Button>
      )}
      {!mayEdit && <ReportForm target="recipe" name={recipe.slug} />}
      {edit.error && <p role="alert">{describeProblem(edit.error)}</p>}
      {administrator && (
        <details>
          <summary>{t('tools.hide')}</summary>
          <Form
            submitLabel={t('tools.hide.submit')}
            onSubmit={({ note = '' }) => hide.mutateAsync(note)}
          >
            <Field
              name="note"
              label={t('tools.hide.reason')}
              hint={t('tools.hide.hint')}
              required
            />
          </Form>
        </details>
      )}
    </aside>
  );
}
