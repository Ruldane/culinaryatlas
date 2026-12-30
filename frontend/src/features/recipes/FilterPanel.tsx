import { useId, useState } from 'react';

import { Field } from '@/components/forms/Field';
import { Button } from '@/components/ui/Button';
import { useCountries, useIngredients } from '@/features/atlas/useAtlas';
import { t } from '@/i18n';

import styles from './FilterPanel.module.css';
import { type Filters, without } from './filters';
import { isChosen, listShortcuts, toggle } from './shortcuts';

interface FilterPanelProps {
  filters: Filters;
  /** How many filters are on. A small screen shows it on the button that opens the panel. */
  count: number;
  onChange: (filters: Filters) => void;
}

/** Every filter, beside the results. Each choice counts at once. */
export function FilterPanel({ filters, count, onChange }: FilterPanelProps) {
  const [open, setOpen] = useState(false);
  const id = useId();
  return (
    <section className={styles.panel} aria-label={t('search.filters')}>
      <Button
        className={styles.opener}
        aria-expanded={open}
        aria-controls={id}
        onClick={() => {
          setOpen(!open);
        }}
      >
        {count > 0 ? t('search.filters.count', { count }) : t('search.filters')}
      </Button>
      <div id={id} className={open ? styles.groups : styles.closed}>
        {listShortcuts().map(({ title, shortcuts }) => (
          <div key={title} role="group" aria-label={title} className={styles.group}>
            <h2>{title}</h2>
            {shortcuts.map((shortcut) => (
              <Button
                key={shortcut.label}

                aria-pressed={isChosen(filters, shortcut)}
                onClick={() => {
                  onChange(toggle(filters, shortcut));
                }}
              >
                {shortcut.label}
                {shortcut.hint && <small> {shortcut.hint}</small>}
              </Button>
            ))}
          </div>
        ))}
        <CountryChoice filters={filters} onChange={onChange} />
        <IngredientChoice filters={filters} onChange={onChange} />
      </div>
    </section>
  );
}

type ChoiceProps = Pick<FilterPanelProps, 'filters' | 'onChange'>;

function CountryChoice({ filters, onChange }: ChoiceProps) {
  const countries = useCountries().data?.filter(({ recipe_count }) => recipe_count > 0) ?? [];
  const names = countries.map(({ code, name }) => [code, name] as const);
  return (
    <Field
      name="country"
      label={t('search.country')}
      choices={[['', t('search.anyCountry')], ...names]}
      // The countries arrive late: until then, the one of the address has no line to show.
      value={names.some(([code]) => code === filters.country) ? filters.country : ''}
      onChange={({ target }) => {
        const rest = without(filters, 'country', 'term');
        onChange(target.value ? { ...rest, country: target.value } : rest);
      }}
    />
  );
}

function IngredientChoice({ filters, onChange }: ChoiceProps) {
  const ingredients = useIngredients().data ?? [];
  const suggestions = useId();
  return (
    <form
      className={styles.ingredient}
      onSubmit={(event) => {
        event.preventDefault();
        const form = event.currentTarget;
        const name = new FormData(form).get('ingredient');
        if (typeof name !== 'string' || !name.trim()) return;
        onChange({
          ...filters,
          ingredient: [...new Set([...(filters.ingredient ?? []), name.trim()])],
        });
        form.reset();
      }}
    >
      <Field
        name="ingredient"
        label={t('search.ingredient')}
        list={suggestions}
        autoComplete="off"
        maxLength={100}
      />
      <datalist id={suggestions}>
        {ingredients.map(({ slug, name }) => (
          <option key={slug} value={name} />
        ))}
      </datalist>
      <Button type="submit" variant="secondary">
        {t('search.ingredient.add')}
      </Button>
    </form>
  );
}
