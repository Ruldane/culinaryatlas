import { useMutation } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { Panel } from '@/components/ui/Panel';
import { RequireUser } from '@/features/accounts/RequireUser';
import { usePreferences } from '@/features/household/usePreferences';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { SLOT_CHOICES } from '@/features/planning/slots';
import { useRefreshPlanning } from '@/features/planning/usePlanning';
import { type PickedRecipe, RecipePicker } from '@/features/recipes/RecipePicker';
import { usePickedRecipe } from '@/features/recipes/usePickedRecipe';
import { t } from '@/i18n';
import { type BatchPlan, dataOf, keepBatch, type NewBatch, previewBatch } from '@/lib/api';
import { today, weekOf } from '@/i18n/days';

import styles from './batch.module.css';
import { BatchWeek } from './BatchWeek';

export function BatchPage() {
  return <RequireUser>{() => <Batch />}</RequireUser>;
}

const PLACES = [t('batch.first'), t('batch.second'), t('batch.third')] as const;
const MEALS = ['2', '3', '4', '5', '6', '7', '8'].map((count) => [count, count] as const);

interface Shown {
  wanted: NewBatch;
  plan: BatchPlan;
}

function Batch() {
  const refresh = useRefreshPlanning();
  const { data: preferences } = usePreferences();
  const [first, pickFirst] = usePickedRecipe();
  const [others, setOthers] = useState<readonly (PickedRecipe | null)[]>([null, null]);
  const [shown, setShown] = useState<Shown>();
  const chosen = [first, ...others];
  const slugs = chosen.flatMap((recipe) => (recipe ? [recipe.slug] : []));
  const show = useMutation({
    mutationFn: async (wanted: NewBatch) => ({
      wanted,
      plan: await dataOf(previewBatch({ body: wanted })),
    }),
    onSuccess: setShown,
  });
  const keep = useMutation({
    mutationFn: (body: NewBatch) => dataOf(keepBatch({ body })),
    onSuccess: refresh,
  });
  function pick(index: number, recipe: PickedRecipe | null) {
    // What is on the screen no longer answers what is asked.
    setShown(undefined);
    keep.reset();
    if (index === 0) pickFirst(recipe);
    else setOthers(others.map((one, place) => (place === index - 1 ? recipe : one)));
  }
  if (!preferences) return null;
  return (
    <ToolPage tool="batch" title={t('batch.title')} text={t('batch.text')}>
      <Panel>
        <div className={styles.page}>
          <Form
            submitLabel={t('batch.show')}
            onSubmit={async (values) => {
              if (slugs.length === 0) return;
              keep.reset();
              await show.mutateAsync({
                slugs,
                cooked_on: values.day ?? '',
                slot: values.slot as NewBatch['slot'],
                people: Number(values.people),
                meals: Number(values.meals),
              });
            }}
          >
            {PLACES.slice(0, slugs.length + 1).map((label, index) => (
              <RecipePicker
                key={label}
                label={label}
                chosen={chosen[index] ?? null}
                onChoose={(recipe) => {
                  pick(index, recipe);
                }}
              />
            ))}
            {slugs.length === 0 && <p>{t('batch.pick')}</p>}
            <Field
              name="day"
              type="date"
              label={t('batch.day')}
              defaultValue={weekOf(today())[6]}
              min={today()}
              required
            />
            <Field
              name="slot"
              label={t('plan.slot')}
              choices={SLOT_CHOICES}
              defaultValue="dinner"
            />
            <Field name="meals" label={t('batch.meals')} choices={MEALS} defaultValue="4" />
            <Field
              name="people"
              type="number"
              label={t('batch.people')}
              min={1}
              max={12}
              defaultValue={Math.min(preferences.household_size ?? 2, 12)}
              required
            />
          </Form>
          {shown && (
            <BatchWeek
              plan={shown.plan}
              cookedOn={shown.wanted.cooked_on}
              onMove={
                keep.isSuccess
                  ? undefined
                  : (days) => {
                      show.mutate({ ...shown.wanted, days });
                    }
              }
            />
          )}
          {shown && show.error && <p role="alert">{describeProblem(show.error)}</p>}
          {shown && !keep.isSuccess && (
            <div>
              <Button
                aria-disabled={keep.isPending || show.isPending}
                onClick={() => {
                  if (!keep.isPending && !show.isPending) keep.mutate(shown.wanted);
                }}
              >
                {t('batch.keep')}
              </Button>
            </div>
          )}
          {keep.error && <p role="alert">{describeProblem(keep.error)}</p>}
          <p role="status">
            {shown && keep.isSuccess && (
              <>
                {t('batch.kept')}{' '}
                <Link to={`/plan?week=${shown.wanted.cooked_on}`}>{t('plan.recipe.see')}</Link>
              </>
            )}
          </p>
        </div>
      </Panel>
    </ToolPage>
  );
}
