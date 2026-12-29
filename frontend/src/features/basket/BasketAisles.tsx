import { useId } from 'react';

import { FoodPicture } from '@/features/pictures/FoodPicture';
import { pictureOf } from '@/features/pictures/pictureOf';
import { formatQuantity } from '@/features/recipes/quantity';
import { joinNames, t } from '@/i18n';
import type { Aisle, BasketLine } from '@/lib/api';

import styles from './aisles.module.css';

/** The way through a shop. */
const AISLES = [
  'produce',
  'bakery',
  'meat',
  'fish',
  'dairy',
  'pantry',
  'spices',
  'drinks',
  'other',
] as const satisfies readonly Aisle[];

/** The lines to buy by aisle, then what is probably at home. */
export function BasketAisles({ lines }: { lines: BasketLine[] }) {
  const wanted = lines.filter(({ at_home }) => at_home === null);
  const home = lines.filter(({ at_home }) => at_home !== null);
  return (
    <div className={styles.aisles}>
      {wanted.length === 0 && <p>{t('basket.nothing')}</p>}
      {AISLES.map((aisle) => {
        const found = wanted.filter((line) => line.aisle === aisle);
        return found.length > 0 && <Shelf key={aisle} title={t(`aisle.${aisle}`)} lines={found} />;
      })}
      {home.length > 0 && <Shelf title={t('basket.home')} lines={home} />}
    </div>
  );
}

function Shelf({ title, lines }: { title: string; lines: BasketLine[] }) {
  const id = useId();
  return (
    <section aria-labelledby={id}>
      <h3 id={id}>{title}</h3>
      <ul>
        {lines.map((line) => {
          const food = pictureOf(line.name);
          return (
            <li key={`${line.name} ${line.unit ?? ''}`}>
              <span className={styles.drawing}>{food && <FoodPicture food={food} />}</span>
              <span>
                {line.quantity !== null && (
                  <strong>{formatQuantity({ ...line, quantity_max: null })} </strong>
                )}
                {line.name}
              </span>
              <small>{joinNames(line.sources)}</small>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
