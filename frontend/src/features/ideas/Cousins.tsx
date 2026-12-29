import { Link } from 'react-router';

import { RecipePlate } from '@/features/recipes/RecipePlate';
import { joinNames, nameCountry, t } from '@/i18n';

import styles from './Cousins.module.css';
import { useCousins } from './useIdeas';

/** Dishes of other countries that share the same idea. */
export function Cousins({ slug }: { slug: string }) {
  const { data: cousins } = useCousins(slug);
  if (!cousins || cousins.length === 0) return null;
  return (
    <section className={styles.cousins} aria-labelledby="cousins-title" data-reveal="">
      <h2 id="cousins-title">{t('cousins.title')}</h2>
      <p>{t('cousins.text')}</p>
      <ul>
        {cousins.map(({ recipe, shared }) => (
          <li key={recipe.slug}>
            <RecipePlate recipe={recipe} size="small" className={styles.plate} />
            <small>{joinNames(recipe.countries.map(nameCountry))}</small>
            <h3>
              <Link to={`/recipes/${recipe.slug}`}>{recipe.title}</Link>
            </h3>
            <p>{t('cousins.shared', { names: joinNames(shared) })}</p>
          </li>
        ))}
      </ul>
    </section>
  );
}
