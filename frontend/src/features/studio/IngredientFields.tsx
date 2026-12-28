import type { KeyboardEvent } from 'react';
import { useFieldArray, useFormContext } from 'react-hook-form';

import { Field } from '@/components/forms/Field';
import { t } from '@/i18n';

import { type DraftValues, EMPTY_LINE, UNITS } from './draftForm';
import { ListProblem } from './ListProblem';
import styles from './rows.module.css';
import { RowTools } from './RowTools';

const UNIT_CHOICES = [
  ['', t('unit.none')] as const,
  ...UNITS.map((unit) => [unit, t(`unit.${unit}`)] as const),
];

/** The list of ingredients. Enter opens the next line. */
export function IngredientFields() {
  const { control, register } = useFormContext<DraftValues>();
  const { fields, append, insert, remove, move } = useFieldArray({ control, name: 'ingredients' });
  const openNext = (index: number) => (event: KeyboardEvent) => {
    if (event.key !== 'Enter') return;
    event.preventDefault();
    insert(index + 1, EMPTY_LINE, { focusName: `ingredients.${String(index + 1)}.quantity` });
  };
  return (
    <section aria-labelledby="ingredients-title">
      <h2 id="ingredients-title">{t('recipe.ingredients')}</h2>
      <ListProblem name="ingredients" />
      <ul className={styles.rows}>
        {fields.map((line, index) => (
          <li key={line.id} className={styles.line}>
            <Field
              label={t('line.quantity')}
              placeholder="1 1/2"
              maxLength={40}
              autoComplete="off"
              onKeyDown={openNext(index)}
              {...register(`ingredients.${index}.quantity`)}
            />
            <Field
              label={t('line.unit')}
              choices={UNIT_CHOICES}
              {...register(`ingredients.${index}.unit`)}
            />
            <Field
              label={t('line.name')}
              maxLength={200}
              autoComplete="off"
              onKeyDown={openNext(index)}
              {...register(`ingredients.${index}.name`)}
            />
            <Field
              label={t('line.note')}
              placeholder={t('line.note.example')}
              maxLength={200}
              autoComplete="off"
              onKeyDown={openNext(index)}
              {...register(`ingredients.${index}.note`)}
            />
            <Field
              label={t('line.section')}
              placeholder={t('line.section.example')}
              maxLength={200}
              autoComplete="off"
              onKeyDown={openNext(index)}
              {...register(`ingredients.${index}.section`)}
            />
            <RowTools
              name={t('line.title', { number: index + 1 })}
              index={index}
              count={fields.length}
              onMove={move}
              onRemove={remove}
            />
          </li>
        ))}
      </ul>
      <button
        type="button"
        className={`quiet ${styles.add ?? ''}`}
        onClick={() => {
          append(EMPTY_LINE, { focusName: `ingredients.${String(fields.length)}.quantity` });
        }}
      >
        {t('line.add')}
      </button>
    </section>
  );
}
