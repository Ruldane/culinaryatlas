import { useMutation } from '@tanstack/react-query';
import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { MatchLines } from '@/features/household/MatchLines';
import { usePreferences } from '@/features/household/usePreferences';
import { useWastePlan } from '@/features/ideas/useIdeas';
import { useRefreshPlanning } from '@/features/planning/usePlanning';
import { RecipePlate } from '@/features/recipes/RecipePlate';
import { EmptyPlate } from '@/features/pictures/EmptyPlate';
import { HowItWorks } from '@/features/help/HowItWorks';
import { joinNames, t } from '@/i18n';
import { addMeal, dataOf, type ExpiringFood, type WasteIdea } from '@/lib/api';
import { formatDay, formatWeekday } from '@/lib/days';

import styles from './ideas.module.css';

export function WastePage() {
  return <RequireUser>{() => <Waste />}</RequireUser>;
}

const nameFood = ({ name, expires_on }: ExpiringFood) =>
  t('waste.by', { name, date: formatDay(expires_on) });

function Waste() {
  const { data, error } = useWastePlan();
  return (
    <div className={styles.page}>
      <PageTitle>{t('waste.title')}</PageTitle>
      <header>
        <h1>{t('waste.title')}</h1>
        <HowItWorks tool="waste" />
        <p>{t('waste.text')}</p>
      </header>
      {error && <p role="alert">{describeProblem(error)}</p>}
      {!data && !error && <Waiting />}
      {data && data.ideas.length + data.left.length === 0 && (
        <EmptyPlate foods={['greens', 'carrot', 'eggplant', 'cheese']}>
          <p>
            {t('waste.empty')} <Link to="/pantry">{t('waste.empty.pantry')}</Link>
          </p>
        </EmptyPlate>
      )}
      {data && data.ideas.length > 0 && (
        <>
          <ol className={styles.days}>
            {data.ideas.map((idea) => (
              <Dinner key={idea.day} idea={idea} />
            ))}
          </ol>
          <PlanThem ideas={data.ideas} />
        </>
      )}
      {data && data.left.length > 0 && (
        <p>{t('waste.left', { names: joinNames(data.left.map(nameFood)) })}</p>
      )}
    </div>
  );
}

function Dinner({ idea }: { idea: WasteIdea }) {
  const { recipe } = idea.match;
  return (
    <li data-reveal="">
      <p className={styles.day}>
        {formatWeekday(idea.day)} <small>{formatDay(idea.day)}</small>
      </p>
      <RecipePlate recipe={recipe} size="small" className={styles.plate} />
      <div>
        <h2>
          <Link to={`/recipes/${recipe.slug}`}>{recipe.title}</Link>
        </h2>
        <p className={styles.saves}>
          {t('waste.saves', { names: joinNames(idea.saves.map(nameFood)) })}
        </p>
        <MatchLines match={idea.match} />
      </div>
    </li>
  );
}

/** One question, then the whole week enters the plan. */
function PlanThem({ ideas }: { ideas: WasteIdea[] }) {
  const refresh = useRefreshPlanning();
  const { data: preferences } = usePreferences();
  const servings = preferences?.household_size ?? null;
  const plan = useMutation({
    mutationFn: async () => {
      for (const { day, match } of ideas) {
        const { slug } = match.recipe;
        await dataOf(addMeal({ body: { slug, day, slot: 'dinner', servings } }));
      }
    },
    onSettled: refresh,
  });
  if (plan.isSuccess) {
    return (
      <p role="status">
        {t('waste.planned')}{' '}
        <Link to={`/plan?week=${ideas[0]?.day ?? ''}`}>{t('waste.planned.see')}</Link>
      </p>
    );
  }
  return (
    <div>
      {!plan.isPending && (
        <ConfirmButton
          label={t('waste.plan')}
          question={t('waste.plan.question', { count: ideas.length })}
          confirmLabel={t('waste.plan.yes')}
          onConfirm={() => {
            plan.mutate();
          }}
        />
      )}
      {plan.error && <p role="alert">{describeProblem(plan.error)}</p>}
    </div>
  );
}
