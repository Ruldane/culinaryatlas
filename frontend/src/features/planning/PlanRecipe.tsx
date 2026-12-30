import { useMutation } from '@tanstack/react-query';
import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { useCurrentUser } from '@/features/accounts/useSession';
import { usePreferences } from '@/features/household/usePreferences';
import { t } from '@/i18n';
import { addMeal, dataOf, type NewMeal, type RecipeDetail } from '@/lib/api';
import { formatDay, today } from '@/i18n/days';

import { SLOT_CHOICES } from './slots';
import styles from './planning.module.css';
import { useRefreshPlanning } from './usePlanning';

/** Put the recipe on a day, for the number of people of the household. */
export function PlanRecipe({ recipe }: { recipe: RecipeDetail }) {
  const user = useCurrentUser();
  const { data: preferences } = usePreferences();
  const refresh = useRefreshPlanning();
  const plan = useMutation({
    mutationFn: (body: NewMeal) => dataOf(addMeal({ body })),
    onSuccess: refresh,
  });
  if (!user || !preferences) return null;
  return (
    <details className={styles.plan}>
      <summary>{t('plan.recipe')}</summary>
      <Form
        submitLabel={t('plan.recipe.submit')}
        onSubmit={({ day = '', slot, servings }) =>
          plan.mutateAsync({
            slug: recipe.slug,
            day,
            slot: slot as NewMeal['slot'],
            servings: servings ? Number(servings) : null,
          })
        }
      >
        <Field name="day" type="date" label={t('plan.day')} defaultValue={today()} required />
        <Field
          name="slot"
          label={t('plan.slot')}
          choices={SLOT_CHOICES}
          defaultValue={SLOT_CHOICES[2][0]}
        />
        {recipe.servings !== null && (
          <Field
            name="servings"
            type="number"
            min={1}
            max={100}
            label={t('plan.servings')}
            defaultValue={preferences.household_size ?? recipe.servings}
            required
          />
        )}
      </Form>
      {recipe.servings !== null && (
        <p>
          <Link to={`/batch?recipe=${recipe.slug}`}>{t('batch.link')}</Link>
        </p>
      )}
      <p role="status">
        {plan.data && (
          <>
            {t('plan.recipe.done', { day: formatDay(plan.data.day) })}{' '}
            <Link to={`/plan?week=${plan.data.day}`}>{t('plan.recipe.see')}</Link>
          </>
        )}
      </p>
    </details>
  );
}
