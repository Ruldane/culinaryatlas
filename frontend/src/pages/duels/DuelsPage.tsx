import { useState } from 'react';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { Ring } from '@/features/duels/Ring';
import { useDuels, useStartDuel } from '@/features/duels/useDuels';
import { HowItWorks } from '@/features/help/HowItWorks';
import { type PickedRecipe, RecipePicker } from '@/features/recipes/RecipePicker';
import { usePickedRecipe } from '@/features/recipes/usePickedRecipe';
import { t } from '@/i18n';
import { addDays, today } from '@/lib/days';

import styles from './duels.module.css';

export function DuelsPage() {
  return (
    <RequireUser>
      {() => (
        <div className={styles.page}>
          <PageTitle>{t('duel.title')}</PageTitle>
          <header>
            <h1>{t('duel.title')}</h1>
            <HowItWorks tool="duels" />
            <p>{t('duel.text')}</p>
          </header>
          <NewDuel />
          <Rings />
        </div>
      )}
    </RequireUser>
  );
}

function NewDuel() {
  const [left, pickLeft] = usePickedRecipe();
  const [right, pickRight] = useState<PickedRecipe | null>(null);
  const start = useStartDuel();
  return (
    <section className={styles.start} aria-labelledby="start-title">
      <h2 id="start-title">{t('duel.new')}</h2>
      <p>{t('duel.new.text')}</p>
      <div className={styles.pickers}>
        <RecipePicker label={t('duel.left')} chosen={left} onChoose={pickLeft} />
        <RecipePicker label={t('duel.right')} chosen={right} onChoose={pickRight} />
      </div>
      {left && right && (
        <Form
          submitLabel={t('duel.start')}
          onSubmit={async ({ closes_on = '' }) => {
            await start.mutateAsync({ left: left.slug, right: right.slug, closes_on });
            pickRight(null);
          }}
        >
          <Field
            name="closes_on"
            label={t('duel.until')}
            type="date"
            defaultValue={addDays(today(), 30)}
            min={addDays(today(), 3)}
            max={addDays(today(), 90)}
            required
          />
        </Form>
      )}
      <p role="status">{start.isSuccess && t('duel.started')}</p>
    </section>
  );
}

function Rings() {
  const { data: duels, error } = useDuels();
  if (error) return <p role="alert">{describeProblem(error)}</p>;
  if (!duels) return <Waiting />;
  return (
    <section aria-labelledby="rings-title">
      <h2 id="rings-title">{t('duel.list')}</h2>
      {duels.length === 0 ? (
        <p>{t('duel.none')}</p>
      ) : (
        <ul className={styles.rings}>
          {duels.map((duel) => (
            <li key={duel.id}>
              <Ring duel={duel} />
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
