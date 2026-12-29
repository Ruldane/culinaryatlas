import { CountryPlate } from '@/features/atlas/CountryPlate';
import { RecipePlate } from '@/features/recipes/RecipePlate';
import type { PickedRecipe } from '@/features/recipes/RecipePicker';
import { formatDate, nameCountry, t } from '@/i18n';
import type { CountryName } from '@/lib/api';

import styles from './Postcard.module.css';

interface PostcardProps {
  to: string;
  words: string;
  signature: string;
  country: CountryName | null;
  recipe: PickedRecipe | null;
  writtenAt: string;
}

/** The two sides of a card: the dish, then the words with their stamp. */
export function Postcard({ to, words, signature, country, recipe, writtenAt }: PostcardProps) {
  const place = country ? nameCountry(country) : '';
  return (
    <div className={styles.card}>
      <div className={styles.front}>
        {recipe ? (
          <RecipePlate recipe={recipe} size="medium" className={styles.plate} />
        ) : (
          <CountryPlate country={country?.code} seed={words} className={styles.plate} />
        )}
        <p>
          <span>{t('postcard.from', { place })}</span>
          {recipe && <strong>{recipe.title}</strong>}
        </p>
      </div>
      <div className={styles.back}>
        <div className={styles.words}>
          <p>{words}</p>
          <p className={styles.signature}>{signature}</p>
        </div>
        <div className={styles.address}>
          <Stamp country={country} seed={recipe?.slug ?? words} writtenAt={writtenAt} />
          <p>
            <small>{t('postcard.for')}</small>
            {to}
          </p>
        </div>
      </div>
    </div>
  );
}

interface StampProps {
  country: CountryName | null;
  seed: string;
  writtenAt: string;
}

function Stamp({ country, seed, writtenAt }: StampProps) {
  return (
    <div className={styles.corner}>
      <div className={styles.stamp}>
        <CountryPlate country={country?.code} seed={seed} />
        <small>{country ? nameCountry(country) : t('postcard.world')}</small>
      </div>
      <svg viewBox="0 0 120 60" className={styles.mark} aria-hidden="true" focusable="false">
        <circle cx="30" cy="30" r="26" />
        <circle cx="30" cy="30" r="19" />
        <path d="M58 14q8 6 16 0t16 0 16 0 12 0M58 26q8 6 16 0t16 0 16 0 12 0M58 38q8 6 16 0t16 0 16 0 12 0" />
      </svg>
      <small className={styles.date}>{formatDate(writtenAt)}</small>
    </div>
  );
}
