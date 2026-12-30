import { Link, useSearchParams } from 'react-router';

import { PageHeader } from '@/components/ui/PageHeader';
import { Page } from '@/components/ui/Page';
import { Field } from '@/components/forms/Field';
import { useCountries } from '@/features/atlas/useAtlas';
import { CourseBar } from '@/features/recipes/CourseBar';
import { FilterPanel } from '@/features/recipes/FilterPanel';
import {
  type Filters,
  listActive,
  readFilters,
  without,
  writeFilters,
} from '@/features/recipes/filters';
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
  const change = (wanted: Filters) => {
    setAddress(writeFilters(wanted), { preventScrollReset: true });
  };
  return (
    <Page title={filters.query ?? t('search.title')} className={styles.page}>
      <PageHeader title={t('search.title')} />
      <SearchForm
        // Other words in the address mean other words in the box.
        key={filters.query}
        words={filters.query}
        onSearch={(query) => {
          change({ ...without(filters, 'query'), ...(query && { query }) });
        }}
      />
      <CourseBar
        chosen={filters.course}
        onChoose={(course) => {
          change({ ...without(filters, 'course'), ...(course && { course }) });
        }}
      />
      <div className={styles.shelf}>
        <FilterPanel filters={filters} count={active.length} onChange={change} />
        <div className={styles.results}>
          {active.length > 0 && (
            <nav className={styles.active} aria-label={t('search.active')}>
              {active.map(({ label, without: others }) => (
                <Link
                  key={label}
                  to={{ search: writeFilters(others).toString() }}
                  preventScrollReset
                  aria-label={t('search.remove', { filter: label })}
                >
                  {label} <span aria-hidden="true">×</span>
                </Link>
              ))}
              {active.length > 1 && (
                <Link to="/recipes" preventScrollReset>
                  {t('search.clear')}
                </Link>
              )}
            </nav>
          )}
          <RecipeResults filters={filters} main>
            <Field
              name="sort"
              label={t('search.sort')}
              choices={[
                ['', t(filters.query ? 'search.sort.best' : 'search.sort.newest')],
                ['quickest', t('search.sort.quickest')],
              ]}
              value={filters.sort ?? ''}
              onChange={({ target }) => {
                const rest = without(filters, 'sort');
                change(target.value ? { ...rest, sort: 'quickest' } : rest);
              }}
            />
          </RecipeResults>
        </div>
      </div>
    </Page>
  );
}
