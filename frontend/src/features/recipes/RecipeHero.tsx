import { type ReactNode, useEffect, useRef } from 'react';
import { Link } from 'react-router';

import { useOutline } from '@/features/atlas/shapes';
import { Orbit } from '@/features/pictures/Orbit';
import { type Mood, picturesOf } from '@/features/pictures/pictureOf';
import { landPlate } from '@/features/pictures/plateFlight';
import { nameCountry, t } from '@/i18n';
import type { RecipeDetail } from '@/lib/api';

import { OriginLabel } from './Provenance';
import { RecipeFacts } from './RecipeFacts';
import styles from './RecipeHero.module.css';
import { RecipePlate } from './RecipePlate';

interface RecipeHeroProps {
  recipe: RecipeDetail;
  mood: Mood;
  lang?: string;
  children?: ReactNode;
}

/** The dish makes its entrance: its color, its country, and its ingredients around the plate. */
export function RecipeHero({ recipe, mood, lang, children }: RecipeHeroProps) {
  const plate = useRef<HTMLDivElement>(null);
  const outline = useOutline(recipe.countries[0]?.code);
  const foods = picturesOf(
    recipe.ingredients.map(({ name }) => name),
    8,
  );
  const { slug } = recipe;
  useEffect(() => {
    landPlate(slug, plate.current);
  }, [slug]);
  return (
    <header className={styles.hero} data-mood={mood}>
      <div className={styles.field} aria-hidden="true">
        {outline && (
          <svg viewBox="-620 -620 1240 1240" focusable="false">
            <path d={outline} />
          </svg>
        )}
      </div>
      <div className={styles.words}>
        <h1 lang={lang}>{recipe.title || t('studio.untitled')}</h1>
        <p className={styles.places}>
          {recipe.countries.map((country) => (
            <Link key={country.code} to={`/atlas/${country.code}`}>
              {nameCountry(country)}
            </Link>
          ))}
          {recipe.terms.map(({ slug: term, name }) => (
            <span key={term}>{name}</span>
          ))}
        </p>
        <p lang={lang} className={styles.description}>
          {recipe.description}
        </p>
        <RecipeFacts recipe={recipe} />
        <OriginLabel recipe={recipe} />
        {children}
      </div>
      <Orbit foods={foods} className={styles.orbit}>
        <div ref={plate}>
          <RecipePlate recipe={recipe} size="large" className={styles.plate} />
        </div>
      </Orbit>
    </header>
  );
}
