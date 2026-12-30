import { Link } from 'react-router';

import { ButtonLink } from '@/components/ui/Button';
import { CountryPlate } from '@/features/atlas/CountryPlate';
import { RecipePlate } from '@/features/recipes/RecipePlate';
import { nameCountry, t } from '@/i18n';
import type { Guess } from '@/lib/api';

import styles from './memories.module.css';

/** The leads, pinned like photos on the wall of a detective. */
export function Guesses({ guesses }: { guesses: Guess[] }) {
  return (
    <ul className={styles.guesses}>
      {guesses.map(({ name, country, why, confidence, recipe }) => (
        <li key={name} data-confidence={confidence}>
          {recipe ? (
            <RecipePlate recipe={recipe} size="medium" className={styles.plate} />
          ) : (
            <CountryPlate country={country ?? undefined} seed={name} className={styles.plate} />
          )}
          <p className={styles.sure}>{t(`memory.confidence.${confidence}`)}</p>
          <h3>{name}</h3>
          {country && (
            <p className={styles.place}>{nameCountry({ code: country, name: country })}</p>
          )}
          <p>{why}</p>
          {recipe ? (
            <p>
              <ButtonLink to={`/recipes/${recipe.slug}`}>{t('memory.recipe')}</ButtonLink>
            </p>
          ) : (
            <p>
              <Link to={`/recipes?query=${encodeURIComponent(name)}`}>{t('memory.search')}</Link>
            </p>
          )}
        </li>
      ))}
    </ul>
  );
}
