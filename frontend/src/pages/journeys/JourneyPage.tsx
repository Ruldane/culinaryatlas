import { useMutation } from '@tanstack/react-query';
import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { HowItWorks } from '@/features/help/HowItWorks';
import { Road } from '@/features/journeys/Road';
import {
  downloadNotebook,
  useEndJourney,
  useJourney,
  useStartJourney,
} from '@/features/journeys/useJourney';
import { RecipeCards } from '@/features/recipes/RecipeCards';
import { formatDate, nameCountry, t } from '@/i18n';
import type { JourneyState } from '@/lib/api';

import styles from './journeys.module.css';

export function JourneyPage() {
  return (
    <RequireUser>
      {() => (
        <div className={styles.page}>
          <PageTitle>{t('journey.title')}</PageTitle>
          <header>
            <h1>{t('journey.title')}</h1>
            <HowItWorks tool="journey" />
            <p>{t('journey.text')}</p>
          </header>
          <Journey />
        </div>
      )}
    </RequireUser>
  );
}

function Journey() {
  const { data, error } = useJourney();
  if (error) return <p role="alert">{describeProblem(error)}</p>;
  if (!data) return <Waiting />;
  return data.journey ? <Travel journey={data.journey} /> : <Departure ready={data.ready} />;
}

function Departure({ ready }: { ready: number }) {
  const start = useStartJourney();
  if (ready === 0) return <p>{t('journey.empty')}</p>;
  return (
    <section className={styles.departure} aria-labelledby="departure-title">
      <h2 id="departure-title">{t('journey.departure')}</h2>
      <p>{t('journey.ready', { stops: String(ready) })}</p>
      <button
        type="button"
        aria-disabled={start.isPending}
        onClick={() => {
          if (!start.isPending) start.mutate();
        }}
      >
        {t('journey.start')}
      </button>
      {start.error && <p role="alert">{describeProblem(start.error)}</p>}
    </section>
  );
}

function Travel({ journey }: { journey: JourneyState }) {
  const total = String(journey.stops.length);
  return (
    <>
      <section className={styles.map} aria-label={t('journey.road')}>
        <Road journey={journey} />
        <p role="status" className={styles.count}>
          <strong>{journey.cooked}</strong> {t('journey.count', { total })}
        </p>
      </section>
      {journey.next ? (
        <section aria-labelledby="next-title" className={styles.next}>
          <h2 id="next-title">
            {t('journey.next', {
              place: String(journey.next.place),
              country: nameCountry(journey.next),
            })}
          </h2>
          <p>{t('journey.next.text')}</p>
          {journey.recipes.length > 0 ? (
            <RecipeCards heading="h3" recipes={journey.recipes} />
          ) : (
            <p>{t('journey.next.none')}</p>
          )}
          <p>
            <Link to={`/atlas/${journey.next.code}`}>
              {t('journey.more', { country: nameCountry(journey.next) })}
            </Link>
          </p>
        </section>
      ) : (
        <p className={styles.home}>
          {t('journey.home', { date: formatDate(journey.finished_on ?? journey.started_on) })}
        </p>
      )}
      <Notebook journey={journey} />
      <Stops journey={journey} />
    </>
  );
}

function Notebook({ journey }: { journey: JourneyState }) {
  const print = useMutation({ mutationFn: () => downloadNotebook(journey) });
  const end = useEndJourney();
  const problem = print.error ?? end.error;
  return (
    <section className={styles.notebook} aria-labelledby="notebook-title">
      <h2 id="notebook-title">{t('journey.notebook')}</h2>
      <p>{t('journey.notebook.text')}</p>
      <div>
        <button
          type="button"
          aria-disabled={print.isPending}
          onClick={() => {
            if (!print.isPending) print.mutate();
          }}
        >
          {t('journey.print')}
        </button>
        <ConfirmButton
          label={t('journey.end')}
          question={t('journey.end.question')}
          confirmLabel={t('journey.end')}
          onConfirm={() => {
            end.mutate();
          }}
        />
      </div>
      <p role="status">{print.isSuccess && t('journey.printed')}</p>
      {problem && <p role="alert">{describeProblem(problem)}</p>}
    </section>
  );
}

function Stops({ journey }: { journey: JourneyState }) {
  return (
    <section aria-labelledby="stops-title">
      <h2 id="stops-title">{t('journey.stops')}</h2>
      <ol className={styles.stops}>
        {journey.stops.map((stop) => (
          <li key={stop.code} data-cooked={stop.dinner ? '' : undefined}>
            <Link to={`/atlas/${stop.code}`}>{nameCountry(stop)}</Link>
            {stop.dinner && (
              <small>
                {stop.dinner.title}, {formatDate(stop.dinner.cooked_on)}
              </small>
            )}
          </li>
        ))}
      </ol>
    </section>
  );
}
