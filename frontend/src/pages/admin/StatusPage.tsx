import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router';

import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { RequireUser } from '@/features/accounts/RequireUser';
import { formatMoment, formatNumber, t } from '@/i18n';
import { dataOf, readSiteStatus, type SiteStatus } from '@/lib/api';

import styles from './StatusPage.module.css';

/** The groups of numbers, and where a person can act on them. */
const GROUPS = [
  {
    name: 'waiting',
    lines: [
      ['reviews_waiting', '/admin/reviews'],
      ['reports_waiting', '/admin/moderation'],
      ['appeals_waiting', '/admin/moderation'],
    ],
  },
  { name: 'site', lines: [['people'], ['recipes'], ['recipes_without_vectors']] },
  { name: 'work', lines: [['work_waiting'], ['work_failed']] },
  { name: 'ai', lines: [['ai_calls'], ['ai_calls_failed']] },
] as const;

export function StatusPage() {
  return <RequireUser administrator>{() => <Status />}</RequireUser>;
}

function Status() {
  const { data: status, error } = useQuery({
    queryKey: ['site-status'],
    queryFn: ({ signal }) => dataOf(readSiteStatus({ signal })),
    refetchInterval: 60_000,
  });
  return (
    <FormPage title={t('state.title')} text={t('state.text')}>
      {error && <p role="alert">{describeProblem(error)}</p>}
      {status && (
        <div className={styles.status}>
          <Problems problems={status.problems} />
          {GROUPS.map(({ name, lines }) => (
            <section key={name} aria-labelledby={`state-${name}`}>
              <h2 id={`state-${name}`}>{t(`state.${name}`)}</h2>
              <dl className={styles.numbers}>
                {lines.map(([key, path]) => (
                  <div key={key}>
                    <dt>{path ? <Link to={path}>{t(`state.${key}`)}</Link> : t(`state.${key}`)}</dt>
                    <dd>{formatNumber(status[key])}</dd>
                  </div>
                ))}
                {name === 'ai' && (
                  <div>
                    <dt>{t('state.ai_spent')}</dt>
                    <dd>{describeCost(status)}</dd>
                  </div>
                )}
              </dl>
            </section>
          ))}
          <Failures failures={status.failures} />
        </div>
      )}
    </FormPage>
  );
}

function describeCost({ ai_spent, ai_budget }: SiteStatus) {
  const spent = formatNumber(Math.round(Number(ai_spent) * 100) / 100);
  return t('state.ai_spent.of', { spent, budget: formatNumber(Number(ai_budget)) });
}

function Problems({ problems }: Pick<SiteStatus, 'problems'>) {
  if (problems.length === 0) return <p className={styles.fine}>{t('state.fine')}</p>;
  return (
    <section aria-labelledby="problems-title" className={styles.problems}>
      <h2 id="problems-title">{t('state.problems')}</h2>
      <ul>
        {problems.map((problem) => (
          <li key={problem}>{t(`state.problem.${problem}`)}</li>
        ))}
      </ul>
    </section>
  );
}

function Failures({ failures }: Pick<SiteStatus, 'failures'>) {
  if (failures.length === 0) return null;
  return (
    <section aria-labelledby="failures-title">
      <h2 id="failures-title">{t('state.failures')}</h2>
      <ul>
        {failures.map(({ kind, error, failed_at }) => (
          <li key={kind + failed_at}>
            {t('state.failure', { kind, error: error ?? '', date: formatMoment(failed_at) })}
          </li>
        ))}
      </ul>
    </section>
  );
}
