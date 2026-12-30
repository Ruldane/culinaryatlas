import { useId } from 'react';

import styles from './Choices.module.css';

/** Longer than this, a choice is a sentence and takes a wide column. */
const LONG = 24;

interface ChoicesProps<Value extends string> {
  title: string;
  hint?: string;
  options: readonly (readonly [value: Value, label: string])[];
  chosen: readonly Value[];
  onChange: (chosen: readonly Value[]) => void;
}

/** Boxes to tick, as many as wanted. */
export function Choices<Value extends string>(props: ChoicesProps<Value>) {
  const { title, hint, options, chosen, onChange } = props;
  const id = useId();
  return (
    <fieldset className={styles.choices} aria-describedby={hint ? id : undefined}>
      <legend>{title}</legend>
      {hint && <p id={id}>{hint}</p>}
      <div>
        {options.map(([value, label]) => (
          <label key={value} data-long={label.length > LONG || undefined}>
            <input
              type="checkbox"
              checked={chosen.includes(value)}
              onChange={({ target }) => {
                onChange(
                  target.checked ? [...chosen, value] : chosen.filter((item) => item !== value),
                );
              }}
            />
            {label}
          </label>
        ))}
      </div>
    </fieldset>
  );
}
