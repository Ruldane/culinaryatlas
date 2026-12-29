import { useQuery } from '@tanstack/react-query';

import { describeProblem } from '@/components/forms/problems';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { useChangePreferences } from '@/features/household/usePreferences';
import { useRefreshPlanning } from '@/features/planning/usePlanning';
import { RecipeRows } from '@/features/recipes/RecipeRows';
import { HowItWorks } from '@/features/help/HowItWorks';
import { t } from '@/i18n';
import { dataOf, listSuggestions, type SuggestionReason } from '@/lib/api';

import styles from './planning.module.css';

export function DiscoverPage() {
  return <RequireUser>{() => <Discover />}</RequireUser>;
}

function describeReason({ kind, name, because }: SuggestionReason): string {
  return t(`discover.reason.${kind}`, { name: name ?? '', because: because ?? '' });
}

/** Recipes to discover. Nothing is personal before the person agrees. */
function Discover() {
  const refresh = useRefreshPlanning();
  const { data, error } = useQuery({
    queryKey: ['planning', 'suggestions'],
    queryFn: ({ signal }) => dataOf(listSuggestions({ signal })),
  });
  const agree = useChangePreferences();
  const problem = error ?? agree.error;
  // The answer of the person shows at once, and goes back if the server refuses.
  const chosen = agree.isError ? undefined : agree.variables?.personal_suggestions;
  const reasons = new Map(data?.items.map(({ recipe, reason }) => [recipe.slug, reason]));
  return (
    <div className={styles.page}>
      <PageTitle>{t('discover.title')}</PageTitle>
      <h1>{t('discover.title')}</h1>
      <HowItWorks tool="discover" />
      {problem && <p role="alert">{describeProblem(problem)}</p>}
      {!data && !problem && <Waiting />}
      {data && (
        <>
          <div className={styles.consent}>
            <label className={styles.check}>
              <input
                type="checkbox"
                aria-describedby="consent-text"
                checked={chosen ?? data.personal}
                onChange={(event) => {
                  agree.mutate(
                    { personal_suggestions: event.target.checked },
                    { onSuccess: () => void refresh() },
                  );
                }}
              />
              <span>{t('discover.consent')}</span>
            </label>
            <p id="consent-text">{t('discover.consent.text')}</p>
          </div>
          {data.items.length === 0 && <p>{t('discover.empty')}</p>}
          <RecipeRows
            heading="h2"
            recipes={data.items.map(({ recipe }) => recipe)}
            action={({ slug }) => {
              const reason = reasons.get(slug);
              return reason && <p className={styles.muted}>{describeReason(reason)}</p>;
            }}
          />
        </>
      )}
    </div>
  );
}
