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
}

/** A labelled input. Its error comes from the form around it. */
export function Field({ name, label, hint, lines, ...input }: FieldProps) {
  const id = useId();
  const refused = useContext(RefusedFields).includes(name);
  const errorKey = `field.${name}.invalid`;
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
      {lines ? (
        <textarea
          {...shared}
          rows={lines}
          maxLength={input.maxLength}
          defaultValue={input.defaultValue}
        />
      ) : (
        <input {...shared} {...input} />
      )}
      {note && (
        <p id={`${id}-note`} className={error ? styles.error : styles.hint}>
          {note}
        </p>
      )}
    </div>
  );
}
