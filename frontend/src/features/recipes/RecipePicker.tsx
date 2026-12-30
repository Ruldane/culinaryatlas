import { useDeferredValue, useId, useState } from 'react';

import { Button } from '@/components/ui/Button';
import { nameCountry, t } from '@/i18n';
import type { RecipeSummary } from '@/lib/api';

import { RecipePlate } from './RecipePlate';
import styles from './RecipePicker.module.css';
import { useRecipes } from './useRecipes';

export type PickedRecipe = Pick<RecipeSummary, 'slug' | 'title' | 'countries' | 'photo'>;

interface RecipePickerProps {
  label: string;
  chosen: PickedRecipe | null;
  onChoose: (recipe: PickedRecipe | null) => void;
}

/** Look for one dish of the atlas and take it. */
export function RecipePicker({ label, chosen, onChoose }: RecipePickerProps) {
  const id = useId();
  const [words, setWords] = useState('');
  const query = useDeferredValue(words.trim());
  const found = useRecipes(query ? { query } : {}, 6).data?.pages[0]?.items ?? [];
  if (chosen) {
    return (
      <div className={styles.chosen}>
        <RecipePlate recipe={chosen} size="small" />
        <p>
          <small>{label}</small>
          <strong>{chosen.title}</strong>
        </p>
        <Button
          variant="secondary"
          onClick={() => {
            onChoose(null);
          }}
        >
          {t('picker.change')}
        </Button>
      </div>
    );
  }
  return (
    <div className={styles.picker}>
      <label htmlFor={id}>{label}</label>
      <input
        id={id}
        type="search"
        autoComplete="off"
        maxLength={100}
        value={words}
        placeholder={t('picker.words')}
        onChange={({ target }) => {
          setWords(target.value);
        }}
        onKeyDown={(event) => {
          // It stands inside a form that is not ready to be sent.
          if (event.key === 'Enter') event.preventDefault();
        }}
      />
      <ul aria-label={t('picker.results')}>
        {found.map((recipe) => (
          <li key={recipe.slug}>
            <Button
              variant="secondary"
              onClick={() => {
                onChoose(recipe);
              }}
            >
              <RecipePlate recipe={recipe} size="small" />
              <span>
                {recipe.title}
                <small>{recipe.countries.map(nameCountry).join(', ')}</small>
              </span>
            </Button>
          </li>
        ))}
      </ul>
      {query && found.length === 0 && <p>{t('picker.none')}</p>}
    </div>
  );
}
