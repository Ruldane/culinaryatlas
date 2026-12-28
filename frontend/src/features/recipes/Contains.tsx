import { useId } from 'react';

import { usePreferences } from '@/features/household/usePreferences';
import { joinNames, t } from '@/i18n';
import type { RecipeDetail } from '@/lib/api';

import styles from './Contains.module.css';

/** Allergens and other groups, as far as the names of the ingredients tell. */
export function Contains({ recipe }: { recipe: RecipeDetail }) {
  const id = useId();
  const { data: preferences } = usePreferences();
  const { contains, unchecked } = recipe;
  const yours = contains.filter((group) => preferences?.excluded_groups.includes(group));
  const name = (group: (typeof contains)[number]) => t(`group.${group}`);
  return (
    <section className={styles.contains} aria-labelledby={id}>
      <h3 id={id}>{t('contains.title')}</h3>
      {yours.length > 0 && (
        <p className={styles.warning}>
          {t('contains.yours', { names: joinNames(yours.map(name)) })}
        </p>
      )}
      <p>
        {contains.length > 0
          ? t('contains.yes', { names: joinNames(contains.map(name)) })
          : t('contains.none')}
      </p>
      {unchecked.length > 0 && <p>{t('contains.unchecked', { names: joinNames(unchecked) })}</p>}
      <small>{t('contains.note')}</small>
    </section>
  );
}
