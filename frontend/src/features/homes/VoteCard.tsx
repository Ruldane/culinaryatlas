import { useMutation } from '@tanstack/react-query';
import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { RecipePlate } from '@/features/recipes/RecipePlate';
import { formatMoment, hasMessage, joinNames, t } from '@/i18n';
import { addMeal, dataOf, type Vote } from '@/lib/api';
import { formatDay } from '@/lib/days';

import styles from './homes.module.css';
import { useChangeVotes } from './useHome';

/** One question to the home. The counts come when it is over. */
export function VoteCard({ vote }: { vote: Vote }) {
  const { cast, stop } = useChangeVotes();
  const problem = cast.error ?? stop.error;
  const day = formatDay(vote.day);
  return (
    <article className={styles.vote} aria-label={t('vote.of', { day })}>
      <h2>{t('vote.of', { day })}</h2>
      {vote.winner && <Winner vote={vote} />}
      <p role="status">
        {vote.open
          ? t('vote.open', {
              name: vote.started_by,
              voted: String(vote.voted),
              members: String(vote.members),
              moment: formatMoment(vote.closes_at),
            })
          : t(vote.winner ? 'vote.over' : 'vote.nobody')}
      </p>
      <ul className={styles.dishes}>
        {vote.dishes.map(({ recipe, votes, left_out }) => (
          <li key={recipe.slug} data-won={vote.winner === recipe.slug || undefined}>
            <RecipePlate recipe={recipe} size="medium" className={styles.plate} />
            <h3>
              <Link to={`/recipes/${recipe.slug}`}>{recipe.title}</Link>
            </h3>
            {left_out.length > 0 && (
              <p>{t('vote.leftOut', { foods: joinNames(left_out.map(nameLimit)) })}</p>
            )}
            {votes !== null && <p>{t('vote.count', { votes: String(votes) })}</p>}
            {vote.open && (
              <button
                type="button"
                className="quiet"
                aria-pressed={vote.mine === recipe.slug}
                onClick={() => {
                  if (!cast.isPending) cast.mutate({ id: vote.id, slug: recipe.slug });
                }}
              >
                {t('vote.want', { dish: recipe.title })}
              </button>
            )}
          </li>
        ))}
      </ul>
      {problem && <p role="alert">{describeProblem(problem)}</p>}
      {vote.yours && vote.open && (
        <ConfirmButton
          label={t('vote.stop')}
          question={t('vote.stop.question')}
          confirmLabel={t('vote.stop.confirm')}
          onConfirm={() => {
            stop.mutate(vote.id);
          }}
        />
      )}
    </article>
  );
}

/** A group of foods has a name in each language. A food is in the words of the person. */
function nameLimit(limit: string): string {
  const key = `group.${limit}`;
  return hasMessage(key) ? t(key) : limit;
}

function Winner({ vote }: { vote: Vote }) {
  const plan = useMutation({
    mutationFn: (slug: string) =>
      dataOf(addMeal({ body: { slug, day: vote.day, slot: 'dinner' } })),
  });
  const { recipe } = vote.dishes.find(({ recipe: { slug } }) => slug === vote.winner) ?? {};
  if (!recipe) return null;
  return (
    <>
      <p className={styles.winner}>{t('vote.winner', { dish: recipe.title })}</p>
      {plan.isSuccess ? (
        <p role="status">
          {t('vote.planned')} <Link to={`/plan?week=${vote.day}`}>{t('vote.week')}</Link>
        </p>
      ) : (
        <div>
          <button
            type="button"
            aria-disabled={plan.isPending}
            onClick={() => {
              if (!plan.isPending) plan.mutate(recipe.slug);
            }}
          >
            {t('vote.plan')}
          </button>
        </div>
      )}
      {plan.error && <p role="alert">{describeProblem(plan.error)}</p>}
    </>
  );
}
