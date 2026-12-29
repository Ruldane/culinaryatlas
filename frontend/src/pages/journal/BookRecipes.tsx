import { t } from '@/i18n';
import type { BookRecipe } from '@/lib/api';

import styles from './book.module.css';

interface BookRecipesProps {
  recipes: readonly BookRecipe[];
  gone: number;
  onChange: (recipes: readonly BookRecipe[]) => void;
}

/** The recipes of the book, as spines on a shelf, in the order of the pages. */
export function BookRecipes({ recipes, gone, onChange }: BookRecipesProps) {
  const raise = (place: number) => {
    const next = [...recipes];
    next.splice(place - 1, 0, ...next.splice(place, 1));
    onChange(next);
  };
  return (
    <section aria-labelledby="book-pages" className={styles.pages}>
      <h2 id="book-pages">{t('book.pages')}</h2>
      {gone > 0 && <p>{t(gone === 1 ? 'book.gone.one' : 'book.gone.many', { count: gone })}</p>}
      {recipes.length === 0 && <p>{t('book.empty')}</p>}
      <ol>
        {recipes.map(({ slug, title }, place) => (
          <li key={slug}>
            <span>{title}</span>
            {place > 0 && (
              <button
                type="button"
                className="quiet"
                aria-label={t('book.up', { title })}
                onClick={() => {
                  raise(place);
                }}
              >
                <span aria-hidden="true">↑</span>
              </button>
            )}
            <button
              type="button"
              className="quiet"
              aria-label={t('book.remove', { title })}
              onClick={() => {
                onChange(recipes.filter((one) => one.slug !== slug));
              }}
            >
              <span aria-hidden="true">×</span>
            </button>
          </li>
        ))}
      </ol>
    </section>
  );
}
