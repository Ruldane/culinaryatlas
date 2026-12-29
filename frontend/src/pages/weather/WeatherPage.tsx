import { useDeferredValue, useId } from 'react';
import { Link, useSearchParams } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { HowItWorks } from '@/features/help/HowItWorks';
import { RecipeCards } from '@/features/recipes/RecipeCards';
import { SKIES, type Sky, useWeather, type Weather } from '@/features/weather/useWeather';
import { Window } from '@/features/weather/Window';
import { language, nameCountry, t } from '@/i18n';

import styles from './weather.module.css';

const [COLDEST, HOTTEST] = [-20, 42];
const MONTHS = Array.from({ length: 12 }, (_, index) => index + 1);

function nameMonth(month: number): string {
  return new Intl.DateTimeFormat(language, { month: 'long' }).format(new Date(2024, month - 1, 15));
}

/** The weather is in the address: it can be sent to a friend. */
function readWeather(address: URLSearchParams): Weather {
  const degrees = Math.round(Number(address.get('t') ?? 9));
  const month = Math.round(Number(address.get('month') ?? new Date().getMonth() + 1));
  const sky = SKIES.find((one) => one === address.get('sky')) ?? 'rain';
  return {
    temperature: Math.min(HOTTEST, Math.max(COLDEST, degrees || 0)),
    sky,
    month: MONTHS.includes(month) ? month : 1,
  };
}

export function WeatherPage() {
  const id = useId();
  const [address, setAddress] = useSearchParams();
  const weather = readWeather(address);

  function change(name: string, value: string) {
    setAddress(
      (before) => {
        before.set(name, value);
        return before;
      },
      { replace: true, preventScrollReset: true },
    );
  }

  return (
    <div className={styles.page}>
      <PageTitle>{t('weather.title')}</PageTitle>
      <header>
        <h1>{t('weather.title')}</h1>
        <HowItWorks tool="weather" />
        <p>{t('weather.text')}</p>
      </header>
      <div className={styles.look}>
        <Window sky={weather.sky} temperature={weather.temperature} />
        <div className={styles.choices}>
          <fieldset>
            <legend>{t('weather.sky')}</legend>
            {SKIES.map((sky: Sky) => (
              <label key={sky}>
                <input
                  type="radio"
                  name="sky"
                  checked={sky === weather.sky}
                  onChange={() => {
                    change('sky', sky);
                  }}
                />
                {t(`weather.sky.${sky}`)}
              </label>
            ))}
          </fieldset>
          <label htmlFor={`${id}-degrees`}>{t('weather.temperature')}</label>
          <input
            id={`${id}-degrees`}
            type="range"
            min={COLDEST}
            max={HOTTEST}
            value={weather.temperature}
            aria-valuetext={t('weather.degrees', { degrees: String(weather.temperature) })}
            onChange={({ target }) => {
              change('t', target.value);
            }}
          />
          <label htmlFor={`${id}-month`}>{t('weather.month')}</label>
          <select
            id={`${id}-month`}
            value={weather.month}
            onChange={({ target }) => {
              change('month', target.value);
            }}
          >
            {MONTHS.map((month) => (
              <option key={month} value={month}>
                {nameMonth(month)}
              </option>
            ))}
          </select>
        </div>
      </div>
      <Plates weather={weather} />
    </div>
  );
}

function Plates({ weather }: { weather: Weather }) {
  const { temperature, sky, month } = weather;
  // The slider moves faster than the answers.
  const { data, error } = useWeather({ temperature: useDeferredValue(temperature), sky, month });
  if (error) return <p role="alert">{describeProblem(error)}</p>;
  if (!data) return <Waiting />;
  return (
    <>
      <p role="status" className={styles.found}>
        {data.countries.length > 0
          ? t('weather.found', { countries: data.countries.map(nameCountry).join(', ') })
          : t('weather.none')}
      </p>
      {data.countries.map((country) => (
        <section key={country.code} aria-labelledby={`sky-${country.code}`}>
          <h2 id={`sky-${country.code}`}>
            <Link to={`/atlas/${country.code}`}>{nameCountry(country)}</Link>
          </h2>
          <p>
            {t('weather.usual', {
              month: nameMonth(month),
              degrees: String(country.temperature),
              rain: String(country.rain),
            })}
          </p>
          <RecipeCards heading="h3" recipes={country.recipes} />
        </section>
      ))}
      <p className={styles.source}>
        {t('weather.honest')} {data.source} {data.credit},{' '}
        <a href={data.license}>{t('weather.license')}</a>.
      </p>
    </>
  );
}
