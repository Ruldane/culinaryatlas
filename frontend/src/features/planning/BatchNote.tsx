import { useMutation } from '@tanstack/react-query';

import { describeProblem } from '@/components/forms/problems';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { t } from '@/i18n';
import { dataOf, type MealBatch, removeBatch } from '@/lib/api';
import { formatDay } from '@/i18n/days';

import { useRefreshPlanning } from './usePlanning';

/** What a line of the plan says about the cooking it comes from. */
export function BatchNote({ batch: { id, kept, cooked_on, cooks } }: { batch: MealBatch }) {
  const refresh = useRefreshPlanning();
  const remove = useMutation({
    mutationFn: () => dataOf(removeBatch({ path: { batch_id: id } })),
    onSuccess: refresh,
  });
  if (kept) {
    return (
      <p>
        <small>{t(`batch.note.${kept}`, { day: formatDay(cooked_on) })}</small>
      </p>
    );
  }
  return (
    <>
      <p>
        <small>{t('batch.note.now', { cooks })}</small>
      </p>
      <ConfirmButton
        label={t('batch.remove')}
        question={t('batch.remove.question')}
        confirmLabel={t('batch.remove.confirm')}
        onConfirm={() => {
          remove.mutate();
        }}
      />
      {remove.error && <p role="alert">{describeProblem(remove.error)}</p>}
    </>
  );
}
