import { type ComponentProps, useContext, useId } from 'react';

import { hasMessage, t } from '@/i18n';

import styles from './Field.module.css';
import { RefusedFields } from './problems';

interface FieldProps extends Omit<ComponentProps<'input'>, 'name'> {
  name: string;
  label: string;
  hint?: string;
  /** Show a box of several lines instead of one. */
  lines?: number;
  /** Show a list to choose from: values and their labels. */
  choices?: readonly (readonly [value: string, label: string])[];
}

/** A labelled input. Its error comes from the form around it. */
export function Field({ name, label, hint, lines, choices, ...input }: FieldProps) {
  const id = useId();
  // One wrong line of a list makes the whole box wrong: `foods.0` belongs to `foods`.
  const refused = useContext(RefusedFields).some(
    (field) => field === name || field.replace(/\.\d+$/, '') === name,
  );
  // Every line of a list has the same texts, whatever its number.
  const errorKey = `field.${name.replace(/\.\d+/g, '')}.invalid`;
  const error = refused && hasMessage(errorKey) ? t(errorKey) : undefined;
  const note = error ?? hint;
  const shared = {
    id,
    name,
    'aria-invalid': refused || undefined,
    'aria-describedby': note ? `${id}-note` : undefined,
  };
  return (
    <div className={styles.field}>
      <label htmlFor={id}>{label}</label>
      {choices ? (
        <select {...(input as ComponentProps<'select'>)} {...shared}>
          {choices.map(([value, text]) => (
            <option key={value} value={value}>
              {text}
            </option>
          ))}
        </select>
      ) : lines ? (
        <textarea {...(input as ComponentProps<'textarea'>)} {...shared} rows={lines} />
      ) : (
        <input {...input} {...shared} />
      )}
      {note && (
        <p id={`${id}-note`} className={error ? styles.error : styles.hint}>
          {note}
        </p>
      )}
    </div>
  );
}
