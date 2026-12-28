import { Link, useSearchParams } from 'react-router';

import { PageTitle } from '@/components/ui/PageTitle';
import { useCountries } from '@/features/atlas/useAtlas';
import { listActive, readFilters, writeFilters } from '@/features/recipes/filters';
import { RecipeResults } from '@/features/recipes/RecipeResults';
import { SearchForm } from '@/features/recipes/SearchForm';
import { t } from '@/i18n';

import styles from './RecipesPage.module.css';

export function RecipesPage() {
  const [address, setAddress] = useSearchParams();
  const filters = readFilters(address);
  const { data: countries } = useCountries();
  const active = listActive(
    filters,
    (code) => countries?.find((country) => country.code === code)?.name ?? code,
  );
  return (
    <div className={styles.page}>
      <PageTitle>{filters.query ?? t('search.title')}</PageTitle>
      <h1>{t('search.title')}</h1>
      <SearchForm
        // A new address means new values in the fields.
        key={address.toString()}
        filters={filters}
        onSearch={(wanted) => {
          setAddress(writeFilters(wanted));
        }}
      />
      {active.length > 0 && (
        <nav className={styles.active} aria-label={t('search.active')}>
          {active.map(({ label, without }) => (
            <Link
              key={label}
              to={{ search: writeFilters(without).toString() }}
              aria-label={t('search.remove', { filter: label })}
            >
              {label} <span aria-hidden="true">×</span>
            </Link>
          ))}
          {active.length > 1 && <Link to="/recipes">{t('search.clear')}</Link>}
        </nav>
      )}
      <div className={styles.results}>
        <RecipeResults filters={filters} main />
      </div>
    </div>
  );
}
