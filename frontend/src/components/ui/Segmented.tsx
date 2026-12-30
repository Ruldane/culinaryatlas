import styles from './Segmented.module.css';

interface SegmentedProps<Value extends string> {
  /** What is chosen, for those who do not see the buttons side by side. */
  label: string;
  options: readonly (readonly [value: Value, label: string])[];
  chosen: Value;
  onChoose: (value: Value) => void;
}

/** A few ways to see the same thing, one at a time. */
export function Segmented<Value extends string>(props: SegmentedProps<Value>) {
  const { label, options, chosen, onChoose } = props;
  return (
    <div role="group" aria-label={label} className={styles.group}>
      {options.map(([value, text]) => (
        <button
          key={value}
          type="button"
          aria-pressed={value === chosen}
          onClick={() => {
            onChoose(value);
          }}
        >
          {text}
        </button>
      ))}
    </div>
  );
}
