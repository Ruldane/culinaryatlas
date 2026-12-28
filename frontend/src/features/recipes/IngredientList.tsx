import { useId } from 'react';

import { t } from '@/i18n';
import type { IngredientItem } from '@/lib/api';

import styles from './IngredientList.module.css';
import { formatQuantity } from './quantity';

interface IngredientListProps {
  items: IngredientItem[];
  factor?: number;
  lang?: string;
}

/** Lines to tick off. Their state stays in the page: it helps once, at the counter. */
export function IngredientList({ items, factor = 1, lang }: IngredientListProps) {
  const id = useId();
  const sections = Map.groupBy(items, (item) => item.section ?? '');
  return (
    <>
      {[...sections].map(([section, lines]) => (
        <div key={section} lang={lang}>
          {section && <h3 className={styles.section}>{section}</h3>}
          <ul className={styles.list}>
            {lines.map((item, index) => {
              const lineId = `${id}-${section}-${String(index)}`;
              return (
                <li key={lineId}>
                  <input type="checkbox" id={lineId} />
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
