import { Link, useNavigate } from 'react-router';

import { Field } from '@/components/forms/Field';
import { AtlasPlate } from '@/components/ui/AtlasPlate';
import { Button } from '@/components/ui/Button';
import { PageTitle } from '@/components/ui/PageTitle';
import { Section } from '@/components/ui/Section';
import { useCountries } from '@/features/atlas/useAtlas';
import { Rooms } from '@/features/kitchen/Rooms';
import { WONDERS } from '@/features/kitchen/map';
import { readFilters, writeFilters } from '@/features/recipes/filters';
import { Orbit } from '@/features/pictures/Orbit';
import { RecipeCards } from '@/features/recipes/RecipeCards';
import { useRecipes } from '@/features/recipes/useRecipes';
import { t } from '@/i18n';

import styles from './HomePage.module.css';

// The home page shows the countries with the most recipes. The atlas has them all.
const MOST = 18;
const AROUND = ['tomato', 'fish', 'chili', 'lemon', 'bread', 'shrimp', 'rice', 'eggplant'] as const;

export function HomePage() {
  return (
    <>
      <PageTitle />
      <section className={styles.hero}>
        <Orbit foods={AROUND} className={styles.plate}>
          <AtlasPlate />
        </Orbit>
        <div className={styles.words}>
          <h1 className={styles.title}>{t('home.title')}</h1>
          <p className={styles.intro}>{t('home.intro')}</p>
          <QuickSearch />
          <p>
            <Link to="/assistant">{t('home.assistant')}</Link>
          </p>
        </div>
      </section>
      <div className={styles.wonders}>
        <Rooms
          title={t('kitchen.group.wonders')}
          text={t('wonders.text')}
          tone="wonders"
          rooms={WONDERS}
          view="list"
          shape="tiles"
        />
      </div>
      <Countries />
      <Recent />
    </>
  );
}

function QuickSearch() {
  const navigate = useNavigate();
  return (
    <search aria-label={t('search.label')}>
      <form
        className={styles.search}
        onSubmit={(event) => {
          event.preventDefault();
          const query = new FormData(event.currentTarget).get('query');
          const wanted = readFilters(
            new URLSearchParams({ query: typeof query === 'string' ? query : '' }),
          );
          void navigate({ pathname: '/recipes', search: writeFilters(wanted).toString() });
        }}
      >
        <Field name="query" type="search" label={t('search.query')} maxLength={100} />
        <Button type="submit">{t('search.submit')}</Button>
      </form>
    </search>
  );
}

/** Names of the countries with recipes, as on the spine of a large book. */
function Countries() {
  const countries = (useCountries().data ?? [])
    .filter(({ recipe_count }) => recipe_count > 0)
    .sort((a, b) => b.recipe_count - a.recipe_count)
    .slice(0, MOST)
    .sort((a, b) => a.name.localeCompare(b.name));
  if (countries.length === 0) return null;
  return (
    <section className={styles.countries} aria-labelledby="countries-title">
      <h2 id="countries-title">{t('home.browse')}</h2>
      <ul>
        {countries.map(({ code, name }) => (
          <li key={code}>
            <Link to={`/atlas/${code}`}>{name}</Link>
          </li>
        ))}
      </ul>
    </section>
  );
}

function Recent() {
  const recipes = useRecipes({}, 5).data?.pages[0]?.items ?? [];
  if (recipes.length === 0) return null;
  return (
    <Section
      title={t('home.recent')}
      actions={<Link to="/recipes">{t('home.allRecipes')}</Link>}
      className={styles.recent}
    >
      <RecipeCards recipes={recipes} heading="h3" />
    </Section>
  );
}
