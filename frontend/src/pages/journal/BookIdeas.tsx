import { Button } from '@/components/ui/Button';
import { t } from '@/i18n';
import type { BookIdeas as Ideas, BookRecipe } from '@/lib/api';

import styles from './book.module.css';

interface BookIdeasProps {
  ideas: Ideas;
  chosen: readonly BookRecipe[];
  onAdd: (recipe: BookRecipe) => void;
}

/** Recipes that this person wrote, cooked or liked, and that are not in the book yet. */
export function BookIdeas({ ideas, chosen, onAdd }: BookIdeasProps) {
  const seen = new Set(chosen.map(({ slug }) => slug));
  return (['mine', 'cooked', 'favorites'] as const).map((name) => {
    // Under the first title that fits, not under each of them.
    const recipes = ideas[name].filter(({ slug }) => !seen.has(slug));
    recipes.forEach(({ slug }) => seen.add(slug));
    if (recipes.length === 0) return null;
    return (
      <section key={name} aria-labelledby={`book-${name}`} className={styles.ideas}>
        <h2 id={`book-${name}`}>{t(`book.${name}`)}</h2>
        <ul>
          {recipes.map((recipe) => (
            <li key={recipe.slug}>
              <Button
                variant="secondary"
                aria-label={t('book.add', { title: recipe.title })}
                onClick={() => {
                  onAdd(recipe);
                }}
              >
                <span aria-hidden="true">+</span> {recipe.title}
              </Button>
            </li>
          ))}
        </ul>
      </section>
    );
  });
}
