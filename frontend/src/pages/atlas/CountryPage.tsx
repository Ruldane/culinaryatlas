import { Link, useParams } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { useOutline } from '@/features/atlas/shapes';
import { useCountry } from '@/features/atlas/useAtlas';
import { RecipeResults } from '@/features/recipes/RecipeResults';
import { countRecipes, t } from '@/i18n';
import { ApiFailure } from '@/lib/api';

import styles from './CountryPage.module.css';

export function CountryPage() {
  const { code = '' } = useParams();
  const { data: country, error } = useCountry(code);
  const outline = useOutline(code);
  if (error instanceof ApiFailure && error.status === 404) {
    return (
      <Notice title={t('country.missing.title')} text={t('country.missing.text')}>
        <Link to="/atlas">{t('country.toAtlas')}</Link>
      </Notice>
    );
  }
  if (error) return <Notice title={t('error.title')} text={describeProblem(error)} />;
  if (!country) return <Waiting />;
  const { name, terms, recipe_count: count } = country;
  return (
    <>
      <PageTitle>{name}</PageTitle>
      <header className={styles.hero}>
        <div className={styles.words}>
          <p>
            <Link to="/atlas">{country.continent}</Link>
          </p>
          <h1>{name}</h1>
          <p className={styles.count}>
            {count > 0 ? countRecipes(count) : t('country.none', { name })}
          </p>
          {terms.length > 0 && (
            <nav className={styles.terms} aria-label={t('country.terms')}>
              {terms.map((term) => (
                <Link key={term.slug} to={`/recipes?country=${code}&term=${term.slug}`}>
                  {term.name}
                </Link>
              ))}
            </nav>
          )}
        </div>
        {outline && (
          <svg
            className={count > 0 ? styles.outline : styles.emptyOutline}
            viewBox="-620 -620 1240 1240"
            aria-hidden="true"
            focusable="false"
          >
            <path d={outline} />
          </svg>
        )}
      </header>
      {count > 0 && (
        <section className={styles.recipes} aria-labelledby="recipes-title">
          <h2 id="recipes-title">{t('search.title')}</h2>
          <RecipeResults filters={{ country: code }} />
        </section>
      )}
    </>
  );
}
