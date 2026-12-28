import type { ReactNode } from 'react';
import { useId } from 'react';

import { Field } from '@/components/forms/Field';
import { useCountries, useIngredients } from '@/features/atlas/useAtlas';
import { t } from '@/i18n';

import { DIFFICULTIES, type Filters, readFilters } from './filters';
import { formatMinutes } from './quantity';
import styles from './SearchForm.module.css';

const TIMES = [20, 30, 45, 60, 120];

interface SearchFormProps {
  filters: Filters;
  onSearch: (filters: Filters) => void;
}

/** Every filter in one form, sent with one button. Nothing changes while the reader chooses. */
export function SearchForm({ filters, onSearch }: SearchFormProps) {
  const countries = useCountries().data?.filter(({ recipe_count }) => recipe_count > 0) ?? [];
  const ingredients = useIngredients().data ?? [];
  const suggestions = useId();
  const chosen = filters.ingredient ?? [];

  function search(form: FormData) {
    const address = new URLSearchParams();
    for (const [name, value] of form) if (typeof value === 'string') address.append(name, value);
    const wanted = readFilters(address);
    const all = [...new Set([...chosen, ...(wanted.ingredient ?? [])])];
    onSearch({
      ...wanted,
      ...(filters.term && { term: filters.term }),
      ...(all.length > 0 && { ingredient: all }),
    });
  }

  return (
    <search aria-label={t('search.label')}>
      <form
        className={styles.form}
        onSubmit={(event) => {
          event.preventDefault();
          search(new FormData(event.currentTarget));
        }}
      >
        <div className={styles.query}>
          <Field
            name="query"
            type="search"
            label={t('search.query')}
            defaultValue={filters.query}
            maxLength={100}
          />
        </div>
        <Select
          // The countries arrive late: only then can the one of the address be chosen.
          key={countries.length}
          name="country"
          label={t('search.country')}
          value={filters.country}
        >
          <option value="">{t('search.anyCountry')}</option>
          {countries.map(({ code, name }) => (
            <option key={code} value={code}>
              {name}
            </option>
          ))}
        </Select>
        <Field
          name="ingredient"
          label={t('search.ingredient')}
          list={suggestions}
          autoComplete="off"
          maxLength={100}
          hint={chosen.length > 0 ? t('search.ingredient.hint') : undefined}
        />
        <datalist id={suggestions}>
          {ingredients.map(({ slug, name }) => (
            <option key={slug} value={name} />
          ))}
        </datalist>
        <Select name="max_time" label={t('search.maxTime')} value={filters.max_time}>
          <option value="">{t('search.anyTime')}</option>
          {TIMES.map((minutes) => (
            <option key={minutes} value={minutes}>
              {t('search.maxTime.option', { time: formatMinutes(minutes) })}
            </option>
          ))}
        </Select>
        <Select name="difficulty" label={t('search.difficulty')} value={filters.difficulty}>
          <option value="">{t('search.anyDifficulty')}</option>
          {DIFFICULTIES.map((level) => (
            <option key={level} value={level}>
              {t(`recipe.difficulty.${level}`)}
            </option>
          ))}
        </Select>
        <button type="submit">{t('search.submit')}</button>
      </form>
    </search>
  );
}

interface SelectProps {
  name: string;
  label: string;
  value: string | number | undefined;
  children: ReactNode;
}

function Select({ name, label, value, children }: SelectProps) {
  const id = useId();
  return (
    <div className={styles.select}>
      <label htmlFor={id}>{label}</label>
      <select id={id} name={name} defaultValue={value ?? ''}>
        {children}
      </select>
    </div>
  );
}
