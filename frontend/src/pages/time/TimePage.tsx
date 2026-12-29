import { useDeferredValue, useId } from 'react';
import { Link, useSearchParams } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { PaintedMap } from '@/features/atlas/PaintedMap';
import { useCountries } from '@/features/atlas/useAtlas';
import { HowItWorks } from '@/features/help/HowItWorks';
import { RecipeCards } from '@/features/recipes/RecipeCards';
import { Arrivals } from '@/features/time/Arrivals';
import { useCountryPast, useWorldPast } from '@/features/time/useTime';
import { shareIn } from '@/features/time/years';
import { countRecipes, nameCountry, t } from '@/i18n';
import type { RecipeSummary, WorldPast } from '@/lib/api';

import styles from './time.module.css';

const START = '1400';

export function TimePage() {
  const { data: world, error } = useWorldPast();
  return (
    <div className={styles.page}>
      <PageTitle>{t('time.title')}</PageTitle>
      <header>
        <h1>{t('time.title')}</h1>
        <HowItWorks tool="time" />
        <p>{t('time.text')}</p>
      </header>
      {error && <p role="alert">{describeProblem(error)}</p>}
      {world ? <Machine world={world} /> : !error && <Waiting />}
    </div>
  );
}

function Machine({ world }: { world: WorldPast }) {
  const id = useId();
  const [address, setAddress] = useSearchParams();
  const { data: countries = [] } = useCountries();
  const asked = Number(address.get('year') ?? START);
  const year = Math.min(world.last_year, Math.max(world.first_year, Math.round(asked) || 0));
  const code = address.get('country') ?? 'IT';

  function change(name: string, value: string) {
    setAddress(
      (before) => {
        before.set(name, value);
        return before;
      },
      { replace: true, preventScrollReset: true },
    );
  }

  const shares = Object.fromEntries(
    world.countries.map((country) => [country.code, shareIn(country, year)]),
  );
  return (
    <>
      <section className={styles.machine} aria-label={t('time.machine')}>
        <PaintedMap
          shares={shares}
          chosen={code}
          onChoose={(chosen) => {
            change('country', chosen);
          }}
        />
        <div className={styles.dial}>
          <label htmlFor={`${id}-year`}>{t('time.year')}</label>
          <output htmlFor={`${id}-year`}>{year}</output>
          <input
            id={`${id}-year`}
            type="range"
            min={world.first_year}
            max={world.last_year}
            step={5}
            value={year}
            onChange={({ target }) => {
              change('year', target.value);
            }}
          />
          <div className={styles.jumps}>
            {[1000, 1490, 1550, 1700, 1900].map((stop) => (
              <button
                key={stop}
                type="button"
                className="quiet"
                aria-pressed={stop === year}
                onClick={() => {
                  change('year', String(stop));
                }}
              >
                {stop}
              </button>
            ))}
          </div>
        </div>
        <p className={styles.legend}>
          <span aria-hidden="true" /> {t('time.legend')}
        </p>
      </section>
      <p className={styles.choose}>
        <label htmlFor={`${id}-country`}>{t('time.country')}</label>
        <select
          id={`${id}-country`}
          value={code}
          onChange={({ target }) => {
            change('country', target.value);
          }}
        >
          {countries
            .filter(({ recipe_count }) => recipe_count > 0)
            .map((country) => (
              <option key={country.code} value={country.code}>
                {country.name}
              </option>
            ))}
        </select>
      </p>
      <Kitchen code={code} year={year} />
    </>
  );
}

/** The kitchen of one country in that year. */
function Kitchen({ code, year }: { code: string; year: number }) {
  // The slider moves faster than the answers.
  const { data: then, error } = useCountryPast(code, useDeferredValue(year));
  if (error) return <p role="alert">{describeProblem(error)}</p>;
  if (!then) return <Waiting />;
  const place = nameCountry(then.country);
  const values = {
    place,
    year: String(then.year),
    possible: String(then.possible_count),
    recipes: countRecipes(then.recipe_count),
  };
  return (
    <section className={styles.kitchen} aria-labelledby="kitchen-then">
      <h2 id="kitchen-then">{t('time.kitchen', values)}</h2>
      <p role="status">{t('time.possible', values)}</p>
      {then.missing.length > 0 ? (
        <>
          <h3>{t('time.missing')}</h3>
          <Arrivals
            arrivals={then.missing}
            about={(count) => t('time.asked', { recipes: countRecipes(count) })}
          />
        </>
      ) : (
        <p>{t('time.nothing')}</p>
      )}
      <Dishes title={t('time.cooked')} recipes={then.possible} />
      <Dishes title={t('time.not')} recipes={then.impossible} />
      <p className={styles.honest}>
        {t('time.honest', { region: then.region })}{' '}
        <Link to={`/atlas/${code}`}>{t('time.toCountry', { place })}</Link>
      </p>
    </section>
  );
}

function Dishes({ title, recipes }: { title: string; recipes: RecipeSummary[] }) {
  if (recipes.length === 0) return null;
  return (
    <>
      <h3>{title}</h3>
      <RecipeCards heading="h4" recipes={recipes} />
    </>
  );
}
