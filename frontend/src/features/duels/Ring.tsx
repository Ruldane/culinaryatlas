import type { CSSProperties } from 'react';
import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { RecipePlate } from '@/features/recipes/RecipePlate';
import { formatDate, t } from '@/i18n';
import type { Corner, DuelView } from '@/lib/api';

import styles from './Ring.module.css';
import { useVote, useWithdrawDuel } from './useDuels';

/** Two plates face to face. The scores come after the vote of the person, or at the end. */
export function Ring({ duel }: { duel: DuelView }) {
  const vote = useVote(duel.id);
  const withdraw = useWithdrawDuel(duel.id);
  const problem = vote.error ?? withdraw.error;
  const { left, right } = duel;
  const winner = duel.closed ? findWinner(left, right) : undefined;
  const names = { left: left.recipe.title, right: right.recipe.title };
  const day = formatDate(duel.closes_on);
  return (
    <article className={styles.ring} aria-label={t('duel.name', names)}>
      <div className={styles.corners}>
        {[left, right].map((corner) => (
          <CornerView
            key={corner.recipe.slug}
            corner={corner}
            duel={duel}
            won={corner === winner}
            onVote={() => {
              if (!vote.isPending) vote.mutate(corner.recipe.slug);
            }}
          />
        ))}
        <span aria-hidden="true" className={styles.versus}>
          {t('duel.versus')}
        </span>
      </div>
      <p className={styles.state} role="status">
        {duel.closed ? t('duel.closed', { date: day }) : t('duel.open', { date: day })}{' '}
        {t('duel.voters', { voters: String(duel.voters) })} {describeState(duel, winner)}
      </p>
      {problem && <p role="alert">{describeProblem(problem)}</p>}
      {duel.can_withdraw && (
        <ConfirmButton
          label={t('duel.withdraw')}
          question={t('duel.withdraw.question')}
          confirmLabel={t('duel.withdraw')}
          onConfirm={() => {
            withdraw.mutate(undefined);
          }}
        />
      )}
    </article>
  );
}

function findWinner(left: Corner, right: Corner): Corner | undefined {
  const difference = (left.votes ?? 0) - (right.votes ?? 0);
  if (difference === 0) return undefined;
  return difference > 0 ? left : right;
}

function describeState(duel: DuelView, winner: Corner | undefined): string {
  if (duel.closed) {
    return winner ? t('duel.won', { dish: winner.recipe.title }) : t('duel.draw');
  }
  if (duel.my_vote) return t('duel.voted');
  return duel.can_vote ? t('duel.can') : t('duel.cook');
}

interface CornerViewProps {
  corner: Corner;
  duel: DuelView;
  won: boolean;
  onVote: () => void;
}

function CornerView({ corner, duel, won, onVote }: CornerViewProps) {
  const { recipe, cooked, votes } = corner;
  const mine = duel.my_vote === recipe.slug;
  return (
    <div className={styles.corner} data-won={won || undefined}>
      <RecipePlate recipe={recipe} size="medium" className={styles.plate} />
      <h3>
        <Link to={`/recipes/${recipe.slug}`}>{recipe.title}</Link>
      </h3>
      <p>{cooked ? t('duel.cooked') : t('duel.not')}</p>
      {votes !== null && (
        <p
          className={styles.score}
          style={{ '--share': votes / Math.max(1, duel.voters) } as CSSProperties}
        >
          <span aria-hidden="true" /> {t('duel.votes', { votes: String(votes) })}
        </p>
      )}
      {duel.can_vote && (
        <Button variant="secondary" aria-pressed={mine} onClick={onVote}>
          {t('duel.vote', { dish: recipe.title })}
        </Button>
      )}
    </div>
  );
}
