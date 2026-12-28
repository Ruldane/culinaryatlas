import { Link } from 'react-router';

import { countRecipes, t } from '@/i18n';
import type { CountryItem } from '@/lib/api';

import styles from './CountryList.module.css';

interface CountryListProps {
  countries: CountryItem[];
  active: string | undefined;
  onActiveChange: (code: string | undefined) => void;
}

/** Every country by continent. Those with recipes come first, in large letters. */
export function CountryList({ countries, active, onActiveChange }: CountryListProps) {
  const continents = Map.groupBy(countries, (country) => country.continent);
  const sorted = [...continents].sort(([a], [b]) => a.localeCompare(b));
  return sorted.map(([continent, members]) => {
    const { cooked = [], empty = [] } = Object.groupBy(members, ({ recipe_count }) =>
      recipe_count > 0 ? 'cooked' : 'empty',
    );
    return (
      <section key={continent} className={styles.continent}>
        <h2>{continent}</h2>
        <div>
          <ul className={styles.cooked}>
            {cooked.map(({ code, name, recipe_count }) => (
              <li key={code}>
                <Link
                  to={`/atlas/${code}`}
                  data-active={code === active || undefined}
                  onPointerEnter={() => {
                    onActiveChange(code);
                  }}
                  onPointerLeave={() => {
                    onActiveChange(undefined);
                  }}
                >
                  {name}
                </Link>{' '}
                <small>{countRecipes(recipe_count)}</small>
              </li>
            ))}
          </ul>
          {empty.length > 0 && (
            <details className={styles.empty}>
              <summary>
                {empty.length === 1
                  ? t('atlas.empty.one')
                  : t('atlas.empty.many', { count: empty.length })}
              </summary>
              <ul>
                {empty.map(({ code, name }) => (
                  <li key={code}>
                    <Link to={`/atlas/${code}`}>{name}</Link>
                  </li>
                ))}
              </ul>
            </details>
          )}
        </div>
      </section>
    );
  });
}
