import { useContext } from 'react';

import { RefusedFields } from '@/components/forms/problems';
import { t } from '@/i18n';

import styles from './rows.module.css';

/** Say that a whole list is missing. */
export function ListProblem({ name }: { name: 'ingredients' | 'steps' | 'countries' }) {
  if (!useContext(RefusedFields).includes(name)) return null;
  return <p className={styles.problem}>{t(`field.${name}.invalid`)}</p>;
}
