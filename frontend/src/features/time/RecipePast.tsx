import { Link } from 'react-router';

import { nameCountry, t } from '@/i18n';

import { Arrivals } from './Arrivals';
import styles from './time.module.css';
import { useRecipeHistory } from './useTime';
import { writeYear } from './years';

/** Under a recipe: the foods that crossed an ocean before they met in this pan. */
export function RecipePast({ slug }: { slug: string }) {
  const { data } = useRecipeHistory(slug);
  const told = data?.countries.filter(({ arrivals }) => arrivals.length > 0) ?? [];
  if (!data || told.length === 0) return null;
  return (
    <section className={styles.history} aria-labelledby="past-title" data-reveal="">
      <h2 id="past-title">{t('time.recipe')}</h2>
      {told.map(({ country, arrivals }) => (
        <div key={country.code}>
          <h3>
            {t('time.recipe.since', {
              country: nameCountry(country),
              year: arrivals[0] ? writeYear(arrivals[0]) : '',
            })}
          </h3>
          <Arrivals arrivals={arrivals} />
        </div>
      ))}
      {data.not_known.length > 0 && (
        <p className={styles.quiet}>
          {t('time.unknown')} <span lang="en">{data.not_known.join(', ')}</span>.
        </p>
      )}
      <p>
        <Link to={`/time?country=${told[0]?.country.code ?? ''}`}>{t('time.toMachine')}</Link>
      </p>
    </section>
  );
}
