import { formatDate, t } from '@/i18n';
import type { RecipeDetail } from '@/lib/api';

import styles from './Provenance.module.css';

/** Where the recipe comes from, near its title. */
export function OriginLabel({ recipe }: { recipe: RecipeDetail }) {
  const source = recipe.source?.title ?? '';
  return (
    <p className={styles.origin} data-origin={recipe.origin}>
      {t(`recipe.origin.${recipe.origin}`, { source })}
    </p>
  );
}

/** Credits that the license of an imported recipe requires. */
export function Credits({ recipe }: { recipe: RecipeDetail }) {
  const { source } = recipe;
  if (!source) return null;
  return (
    <section className={styles.credits} aria-labelledby="credits-title">
      <h2 id="credits-title">{t('recipe.credits')}</h2>
      <p>
        <a href={source.url} rel="external noreferrer">
          {source.title}
        </a>
        {'. '}
        {t('recipe.credits.by', { attribution: source.attribution })}{' '}
        <a href={source.license_url} rel="license noreferrer">
          {source.license}
        </a>
        .
      </p>
      <p>
        {source.revision &&
          t('recipe.credits.version', {
            revision: source.revision,
            date: formatDate(source.retrieved_at),
          })}{' '}
        {source.changes}
      </p>
    </section>
  );
}
