import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useNavigate, useParams } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Button, ButtonLink } from '@/components/ui/Button';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { SETTLED } from '@/features/studio/LeaveGuard';
import { RecipeEditor } from '@/features/studio/RecipeEditor';
import { draftKey, useDraft } from '@/features/studio/useStudio';
import { t } from '@/i18n';
import { ApiFailure, dataOf, deleteRecipe, type Draft, withdrawDraft } from '@/lib/api';

import styles from './studio.module.css';

export function DraftPage() {
  return <RequireUser>{() => <DraftLoader />}</RequireUser>;
}

function DraftLoader() {
  const { id = '' } = useParams();
  const { data: draft, error } = useDraft(id);
  if (error instanceof ApiFailure && error.status < 500 && error.status >= 400) {
    return <Notice title={t('recipe.missing.title')} text={t('studio.missing')} />;
  }
  if (error) return <Notice title={t('error.title')} text={describeProblem(error)} />;
  if (!draft) return <Waiting />;
  return (
    <>
      {draft.status === 'submitted' ? (
        <Submitted draft={draft} />
      ) : (
        <>
          <PageTitle>{draft.title || t('studio.untitled')}</PageTitle>
          <h1 className="visually-hidden">{t('studio.edit.title')}</h1>
          <RecipeEditor key={draft.id} draft={draft} />
        </>
      )}
      <DeleteRecipe draft={draft} />
    </>
  );
}

/** While an administrator reads it, the recipe does not change. */
function Submitted({ draft }: { draft: Draft }) {
  const queries = useQueryClient();
  const takeBack = useMutation({
    mutationFn: () => dataOf(withdrawDraft({ path: { recipe_id: draft.id } })),
    onSuccess: (changed) => {
      queries.setQueryData(draftKey(draft.id), changed);
      void queries.invalidateQueries({ queryKey: ['own-recipes'] });
    },
  });
  return (
    <Notice
      title={t('studio.submitted.title')}
      text={t('studio.submitted.text', { title: draft.title })}
    >
      {takeBack.error && <p role="alert">{describeProblem(takeBack.error)}</p>}
      <div className={styles.actions}>
        <ButtonLink to={`/studio/${draft.id}/preview`}>{t('studio.preview')}</ButtonLink>
        <Button
          variant="secondary"
          onClick={() => {
            takeBack.mutate();
          }}
        >
          {t('studio.withdraw')}
        </Button>
      </div>
    </Notice>
  );
}

function DeleteRecipe({ draft }: { draft: Draft }) {
  const queries = useQueryClient();
  const navigate = useNavigate();
  const remove = useMutation({
    mutationFn: () => dataOf(deleteRecipe({ path: { recipe_id: draft.id } })),
    onSuccess: async () => {
      await navigate('/studio', SETTLED);
      // Searches and pages may still show it.
      await queries.invalidateQueries();
    },
  });
  return (
    <div className={styles.danger}>
      {remove.error && <p role="alert">{describeProblem(remove.error)}</p>}
      <ConfirmButton
        label={t('studio.delete')}
        question={t(draft.slug ? 'studio.delete.published' : 'studio.delete.question')}
        confirmLabel={t('studio.delete.confirm')}
        onConfirm={() => {
          remove.mutate();
        }}
      />
    </div>
  );
}
