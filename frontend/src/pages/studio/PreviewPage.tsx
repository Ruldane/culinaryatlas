import { useQuery } from '@tanstack/react-query';
import { Link, useParams } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { RecipeArticle } from '@/features/recipes/RecipeArticle';
import { t } from '@/i18n';
import { dataOf, previewDraft } from '@/lib/api';

import styles from './studio.module.css';

export function PreviewPage() {
  return <RequireUser>{() => <Preview />}</RequireUser>;
}

/** The recipe as readers would see it. */
function Preview() {
  const { id = '' } = useParams();
  const { data: recipe, error } = useQuery({
    queryKey: ['preview', id],
    queryFn: ({ signal }) => dataOf(previewDraft({ path: { recipe_id: id }, signal })),
    // The words have just changed: never show an older version.
    gcTime: 0,
  });
  if (error) return <Notice title={t('error.title')} text={describeProblem(error)} />;
  if (!recipe) return <Waiting />;
  return (
    <>
      <PageTitle>{t('preview.title', { title: recipe.title || t('studio.untitled') })}</PageTitle>
      <p className={styles.banner}>
        {t('preview.text')} <Link to={`/studio/${id}`}>{t('preview.back')}</Link>
      </p>
      <RecipeArticle recipe={recipe} />
    </>
  );
}
