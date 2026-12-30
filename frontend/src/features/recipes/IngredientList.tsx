import { useId, useState } from 'react';

import { FoodPicture } from '@/features/pictures/FoodPicture';
import { pictureOf } from '@/features/pictures/pictureOf';
import { t } from '@/i18n';
import type { IngredientItem } from '@/lib/api';

import styles from './IngredientList.module.css';
import { MixingBowl } from './MixingBowl';
import { formatQuantity } from '@/i18n/quantity';

interface IngredientListProps {
  items: IngredientItem[];
  factor?: number;
  lang?: string;
  /** Show the bowl that fills as the lines are ticked. */
  bowl?: boolean;
}

/** Lines to tick off. Their state stays in the page: it helps once, at the counter. */
export function IngredientList({ items, factor = 1, lang, bowl = false }: IngredientListProps) {
  const id = useId();
  const [ticked, setTicked] = useState<readonly number[]>([]);
  const lines = items.map((item, position) => ({ item, position }));
  const sections = Map.groupBy(lines, ({ item }) => item.section ?? '');
  return (
    <>
      {[...sections].map(([section, group]) => (
        <div key={section} lang={lang}>
          {section && <h3 className={styles.section}>{section}</h3>}
          <ul className={styles.list}>
            {group.map(({ item, position }) => {
              const lineId = `${id}-${String(position)}`;
              const food = pictureOf(item.name);
              return (
                <li key={lineId}>
                  <input
                    type="checkbox"
                    id={lineId}
                    checked={ticked.includes(position)}
                    onChange={({ target }) => {
                      setTicked(
                        target.checked
                          ? [...ticked, position]
                          : ticked.filter((one) => one !== position),
                      );
                    }}
                  />
                  <span className={styles.drawing}>{food && <FoodPicture food={food} />}</span>
                  <label htmlFor={lineId}>
                    <IngredientText item={item} factor={factor} />
                  </label>
                </li>
              );
            })}
          </ul>
        </div>
      ))}
      {factor !== 1 && items.some((item) => item.quantity === null) && (
        <p className={styles.note}>{t('recipe.unscaled')}</p>
      )}
      {bowl && items.length > 0 && (
        <MixingBowl
          ready={ticked.map((position) => items[position]?.name ?? '')}
          total={items.length}
        />
      )}
    </>
  );
}

function IngredientText({ item, factor }: { item: IngredientItem; factor: number }) {
  if (item.quantity === null) return item.text;
  return (
    <>
      <strong>{formatQuantity(item, factor)}</strong> {item.name}
      {item.note && <span className={styles.detail}>, {item.note}</span>}
    </>
  );
}
