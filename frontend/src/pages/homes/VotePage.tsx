import { useState } from 'react';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { ButtonLink } from '@/components/ui/Button';
import { Panel } from '@/components/ui/Panel';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import styles from '@/features/homes/homes.module.css';
import { useChangeVotes, useVotes } from '@/features/homes/useHome';
import { VoteCard } from '@/features/homes/VoteCard';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { type PickedRecipe, RecipePicker } from '@/features/recipes/RecipePicker';
import { usePickedRecipe } from '@/features/recipes/usePickedRecipe';
import { t } from '@/i18n';
import { ApiFailure } from '@/lib/api';
import { addDays, today } from '@/i18n/days';

export function VotePage() {
  return <RequireUser>{() => <Loaded />}</RequireUser>;
}

function Loaded() {
  const { data: votes, error } = useVotes();
  if (error instanceof ApiFailure && error.code === 'no_home') {
    return (
      <ToolPage tool="vote" title={t('vote.title')} text={t('vote.alone')}>
        <p>
          <ButtonLink to="/our-home">{t('vote.home')}</ButtonLink>
        </p>
      </ToolPage>
    );
  }
  const current = votes?.find(({ open }) => open);
  const old = votes?.filter((vote) => vote !== current) ?? [];
  return (
    <ToolPage tool="vote" title={t('vote.title')} text={t('vote.text')}>
      <Panel>
        {error && <p role="alert">{describeProblem(error)}</p>}
        {!votes && !error && <Waiting />}
        {votes && (current ? <VoteCard key={current.id} vote={current} /> : <NewVote />)}
        {old.length > 0 && (
          <section aria-labelledby="old-title" className={styles.old}>
            <h2 id="old-title">{t('vote.old')}</h2>
            {old.map((vote) => (
              <VoteCard key={vote.id} vote={vote} />
            ))}
          </section>
        )}
      </Panel>
    </ToolPage>
  );
}

/** How long the home has to answer, in minutes. */
const DELAYS = [
  ['30', t('vote.delay.half')],
  ['120', t('vote.delay.two')],
  ['720', t('vote.delay.twelve')],
  ['1440', t('vote.delay.day')],
] as const;

const PLACES = [t('vote.first'), t('vote.second'), t('vote.third')] as const;

function NewVote() {
  const { start } = useChangeVotes();
  const [first, pickFirst] = usePickedRecipe();
  const [others, setOthers] = useState<readonly (PickedRecipe | null)[]>([null, null]);
  const chosen = [first, ...others];
  const slugs = chosen.flatMap((recipe) => (recipe ? [recipe.slug] : []));
  return (
    <Form
      submitLabel={t('vote.ask')}
      success={t('vote.asked')}
      onSubmit={({ day = '', minutes }) =>
        start.mutateAsync({ slugs, day, minutes: Number(minutes) })
      }
    >
      <p>{t('vote.dishes')}</p>
      {PLACES.map((label, index) => (
        <RecipePicker
          key={label}
          label={label}
          chosen={chosen[index] ?? null}
          onChoose={(recipe) => {
            if (index === 0) pickFirst(recipe);
            else setOthers(others.map((one, place) => (place === index - 1 ? recipe : one)));
          }}
        />
      ))}
      <Field
        name="day"
        type="date"
        label={t('vote.day')}
        defaultValue={today()}
        min={today()}
        max={addDays(today(), 30)}
        required
      />
      <Field name="minutes" label={t('vote.delay')} choices={DELAYS} defaultValue="120" />
    </Form>
  );
}
