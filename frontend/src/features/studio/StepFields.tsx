import { useFieldArray, useFormContext } from 'react-hook-form';

import { Field } from '@/components/forms/Field';
import { Button } from '@/components/ui/Button';
import { t } from '@/i18n';

import { type DraftValues, EMPTY_STEP } from './draftForm';
import { ListProblem } from './ListProblem';
import styles from './rows.module.css';
import { RowTools } from './RowTools';

/** The method, one step after the other. */
export function StepFields() {
  const { control, register } = useFormContext<DraftValues>();
  const { fields, append, remove, move } = useFieldArray({ control, name: 'steps' });
  return (
    <section aria-labelledby="method-title">
      <h2 id="method-title">{t('recipe.method')}</h2>
      <ListProblem name="steps" />
      <ol className={`${styles.rows ?? ''} ${styles.steps ?? ''}`}>
        {fields.map((step, index) => (
          <li key={step.id} className={styles.step}>
            <Field
              label={t('step.instruction')}
              lines={3}
              maxLength={2000}
              {...register(`steps.${index}.instruction`)}
            />
            <div className={styles.minutes}>
              <Field
                label={t('step.minutes')}
                inputMode="decimal"
                autoComplete="off"
                {...register(`steps.${index}.minutes`)}
              />
            </div>
            <RowTools
              name={t('step.title', { number: index + 1 })}
              index={index}
              count={fields.length}
              onMove={move}
              onRemove={remove}
            />
          </li>
        ))}
      </ol>
      <Button
        variant="secondary"
        className={styles.add}
        onClick={() => {
          append(EMPTY_STEP, { focusName: `steps.${String(fields.length)}.instruction` });
        }}
      >
        {t('step.add')}
      </Button>
    </section>
  );
}
