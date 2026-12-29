import { useState } from 'react';
import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { LinkToSend } from '@/components/links/LinkToSend';
import { RequireUser } from '@/features/accounts/RequireUser';
import { useDinners, usePlanDinner } from '@/features/dinners/useDinners';
import { HowItWorks } from '@/features/help/HowItWorks';
import { RecipePicker } from '@/features/recipes/RecipePicker';
import { usePickedRecipe } from '@/features/recipes/usePickedRecipe';
import { formatMoment, t } from '@/i18n';
import { toDay } from '@/lib/days';

import styles from './dinners.module.css';

export function DinnersPage() {
  return <RequireUser>{() => <Dinners />}</RequireUser>;
}

/** Today at half past seven, or tomorrow when that is over. As the field writes it. */
function nextDinner(): string {
  const day = new Date();
  if (day.getHours() >= 18) day.setDate(day.getDate() + 1);
  return `${toDay(day)}T19:30`;
}

function Dinners() {
  const [recipe, pick] = usePickedRecipe();
  const [first] = useState(nextDinner);
  const plan = usePlanDinner();
  const { data: dinners, error } = useDinners();
  return (
    <FormPage
      title={t('dinners.title')}
      text={t('dinners.text')}
      help={<HowItWorks tool="dinners" />}
    >
      {plan.data ? (
        <section className={styles.ready}>
          <LinkToSend
            text={t('dinners.link', { recipe: plan.data.dinner.recipe.title })}
            page="/together"
            secret={plan.data.secret}
            subject={t('dinners.mail', { recipe: plan.data.dinner.recipe.title })}
          />
          <Link className="button" to={`/dinners/${plan.data.dinner.id}`}>
            {t('dinners.open')}
          </Link>
        </section>
      ) : (
        <>
          <RecipePicker label={t('dinners.dish')} chosen={recipe} onChoose={pick} />
          {recipe && (
            <Form
              submitLabel={t('dinners.plan')}
              onSubmit={({ serve_at = '' }) =>
                plan.mutateAsync({
                  slug: recipe.slug,
                  serve_at: new Date(serve_at).toISOString(),
                })
              }
            >
              <Field
                name="serve_at"
                type="datetime-local"
                label={t('dinners.hour')}
                hint={t('dinners.hour.hint')}
                defaultValue={first}
                required
              />
            </Form>
          )}
        </>
      )}
      {error && <p role="alert">{describeProblem(error)}</p>}
      {dinners && dinners.length > 0 && (
        <section aria-labelledby="planned-title">
          <h2 id="planned-title">{t('dinners.planned')}</h2>
          <ul className={styles.planned}>
            {dinners.map((dinner) => (
              <li key={dinner.id}>
                <Link to={`/dinners/${dinner.id}`}>{dinner.recipe.title}</Link>
                <small>
                  {formatMoment(dinner.serve_at)},{' '}
                  {dinner.guest_joined
                    ? t('dinners.with', { name: dinner.guest_name ?? t('dinners.guest') })
                    : t('dinners.waiting')}
                </small>
              </li>
            ))}
          </ul>
        </section>
      )}
    </FormPage>
  );
}
