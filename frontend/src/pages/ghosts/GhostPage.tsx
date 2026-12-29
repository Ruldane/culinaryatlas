import { useState } from 'react';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { GhostDrawing } from '@/features/ghosts/GhostDrawing';
import { useGhost } from '@/features/ghosts/useGhost';
import { HowItWorks } from '@/features/help/HowItWorks';
import { RecipeCards } from '@/features/recipes/RecipeCards';
import { t } from '@/i18n';
import type { GhostView } from '@/lib/api';

import styles from './ghosts.module.css';

export function GhostPage() {
  return <RequireUser>{() => <Room />}</RequireUser>;
}

type Game = ReturnType<typeof useGhost>;

function Room() {
  const game = useGhost();
  const { ghost, page, meet, clue, release } = game;
  const problem = page.error ?? meet.error ?? clue.error ?? release.error;
  const total = ghost ? ghost.clues.length + ghost.clues_left : 1;
  return (
    <div className={styles.page}>
      <header>
        <PageTitle>{t('ghost.title')}</PageTitle>
        <h1>{t('ghost.title')}</h1>
        <HowItWorks tool="ghosts" />
        <p>{t('ghost.text')}</p>
        {page.data && (
          <p>
            {t('ghost.score', {
              found: String(page.data.found),
              escaped: String(page.data.escaped),
            })}
          </p>
        )}
      </header>
      <div className={styles.room}>
        <div className={styles.stage}>
          <GhostDrawing
            clarity={ghost ? ghost.clues.length / total : 0}
            named={ghost !== undefined && ghost.status !== 'open'}
          />
        </div>
        <div className={styles.talk}>
          {problem && <p role="alert">{describeProblem(problem)}</p>}
          {page.isPending ? <Waiting /> : ghost ? <Talk game={game} ghost={ghost} /> : null}
          {page.data && ghost?.status !== 'open' && (
            <button
              type="button"
              aria-disabled={meet.isPending}
              onClick={() => {
                if (!meet.isPending) meet.mutate();
              }}
            >
              {ghost ? t('ghost.next') : t('ghost.meet')}
            </button>
          )}
        </div>
      </div>
      {ghost?.recipe && (
        <section aria-labelledby="name-title">
          <h2 id="name-title">
            {t(ghost.status === 'found' ? 'ghost.found' : 'ghost.escaped', {
              title: ghost.recipe.title,
            })}
          </h2>
          <RecipeCards heading="h3" recipes={[ghost.recipe]} />
        </section>
      )}
    </div>
  );
}

function Talk({ game, ghost }: { game: Game; ghost: GhostView }) {
  const { clue, guess, release } = game;
  const [said, setSaid] = useState('');
  const groups = ghost.contains.map((group) => t(`group.${group}`)).join(', ');
  return (
    <>
      <p className={styles.contains}>
        {groups ? t('contains.yes', { names: groups }) : t('contains.none')}{' '}
        <small>{t('contains.note')}</small>
      </p>
      <ol className={styles.clues} aria-label={t('ghost.clues')}>
        {ghost.clues.map(({ kind, text }, index) => (
          <li key={index}>
            <small>{t(`ghost.kind.${kind}`)}</small>
            {text}
          </li>
        ))}
      </ol>
      {ghost.status === 'open' && (
        <>
          <Form
            submitLabel={t('ghost.guess')}
            onSubmit={({ title = '' }) => {
              setSaid(title);
              return guess.mutateAsync(title);
            }}
          >
            <Field
              name="title"
              label={t('ghost.name')}
              maxLength={120}
              autoComplete="off"
              required
            />
          </Form>
          <p role="status" className={styles.answer}>
            {guess.data && guess.data.answer !== 'found'
              ? t(`ghost.answer.${guess.data.answer}`, { title: said })
              : ''}
          </p>
          <div className={styles.tools}>
            {ghost.clues_left > 0 ? (
              <button
                type="button"
                className="quiet"
                aria-disabled={clue.isPending}
                onClick={() => {
                  if (!clue.isPending) clue.mutate();
                }}
              >
                {t('ghost.clue', { left: String(ghost.clues_left) })}
              </button>
            ) : (
              <p>{t('ghost.silent')}</p>
            )}
            <ConfirmButton
              label={t('ghost.release')}
              question={t('ghost.release.question')}
              confirmLabel={t('ghost.release')}
              onConfirm={release.mutate}
            />
          </div>
        </>
      )}
    </>
  );
}
