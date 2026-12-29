import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { useOutline } from '@/features/atlas/shapes';
import { usePassport } from '@/features/journal/useJournal';
import { RecipeRows } from '@/features/recipes/RecipeRows';
import { HowItWorks } from '@/features/help/HowItWorks';
import { formatDate, joinNames, nameContinent, nameCountry, t } from '@/i18n';
import type { ContinentProgress, Stamp } from '@/lib/api';

import styles from './passport.module.css';

export function PassportPage() {
  return <RequireUser>{() => <Passport />}</RequireUser>;
}

function Passport() {
  const { data, error } = usePassport();
  return (
    <div className={styles.page}>
      <PageTitle>{t('passport.title')}</PageTitle>
      <header>
        <h1>{t('passport.title')}</h1>
        <HowItWorks tool="passport" />
        <p>{t('passport.text')}</p>
        <Link to="/journal">{t('journal.done.see')}</Link>
      </header>
      {error && <p role="alert">{describeProblem(error)}</p>}
      {!data && !error && <Waiting />}
      {data && (
        <>
          <section className={styles.book} aria-labelledby="stamps-title">
            <h2 id="stamps-title">{t('passport.stamps')}</h2>
            {data.stamps.length === 0 && <p>{t('passport.empty')}</p>}
            <ul>
              {data.stamps.map((stamp) => (
                <StampMark key={stamp.code} stamp={stamp} />
              ))}
            </ul>
          </section>
          <section aria-labelledby="continents-title">
            <h2 id="continents-title">{t('passport.continents')}</h2>
            <ul className={styles.continents}>
              {data.continents.map((continent) => (
                <Way key={continent.name} continent={continent} />
              ))}
            </ul>
          </section>
          {data.next.length > 0 && (
            <section aria-labelledby="next-title">
              <h2 id="next-title">{t('passport.next')}</h2>
              <RecipeRows recipes={data.next} />
            </section>
          )}
        </>
      )}
    </div>
  );
}

function StampMark({ stamp }: { stamp: Stamp }) {
  const outline = useOutline(stamp.code);
  const date = formatDate(stamp.first_on);
  return (
    <li>
      <Link to={`/atlas/${stamp.code}`}>
        {outline && (
          <svg viewBox="-620 -620 1240 1240" aria-hidden="true" focusable="false">
            <path d={outline} />
          </svg>
        )}
        <strong>{nameCountry(stamp)}</strong>
        <small>
          {stamp.times === 1
            ? t('passport.stamp.once', { date })
            : t('passport.stamp.times', { times: stamp.times, date })}
        </small>
        <small>{joinNames(stamp.dishes)}</small>
      </Link>
    </li>
  );
}

function Way({ continent }: { continent: ContinentProgress }) {
  const { name, cooked, total } = continent;
  return (
    <li>
      <span>{nameContinent(name)}</span>
      <progress value={cooked} max={Math.max(total, 1)} aria-hidden="true" />
      <span>{t('passport.continent', { cooked, total })}</span>
    </li>
  );
}
