import { useId } from 'react';

import { t } from '@/i18n';

import styles from './ScaleControl.module.css';
import { FACTORS, MOST_SERVINGS, type Scale } from './scaling';

interface ScaleControlProps extends Scale {
  /** Servings of the recipe as written. */
  written: number | null;
  /** People at the table of the reader, when they said it. */
  household?: number | null;
  onChange: (scale: Scale) => void;
}

/** Choose the servings, or a multiple when the recipe does not say how many it serves. */
export function ScaleControl({
  written,
  servings,
  factor,
  household,
  onChange,
}: ScaleControlProps) {
  return (
    <div className={styles.scale}>
      {written === null || servings === null ? (
        <Multiples factor={factor} onChange={onChange} />
      ) : (
        <Servings
          written={written}
          servings={servings}
          household={household ?? written}
          onChange={onChange}
        />
      )}
      {factor !== 1 && <p className={styles.note}>{t('scale.times')}</p>}
    </div>
  );
}

interface ServingsProps {
  written: number;
  servings: number;
  household: number;
  onChange: (scale: Scale) => void;
}

function Servings({ written, servings, household, onChange }: ServingsProps) {
  const id = useId();
  const change = (wanted: number) => {
    onChange({ servings: wanted, factor: wanted / written });
  };
  const least = servings <= 1;
  const most = servings >= MOST_SERVINGS;
  return (
    <div className={styles.servings} role="group" aria-labelledby={id}>
      <span id={id}>{t('scale.label')}</span>
      <button
        type="button"
        className="quiet"
        aria-label={t('scale.less')}
        aria-disabled={least}
        onClick={() => {
          if (!least) change(servings - 1);
        }}
      >
        −
      </button>
      <output>{servings}</output>
      <button
        type="button"
        className="quiet"
        aria-label={t('scale.more')}
        aria-disabled={most}
        onClick={() => {
          if (!most) change(servings + 1);
        }}
      >
        +
      </button>
      {servings !== written && (
        <button
          type="button"
          className={styles.reset}
          onClick={() => {
            change(written);
          }}
        >
          {t('scale.reset', { servings: written })}
        </button>
      )}
      {household !== servings && household !== written && (
        <button
          type="button"
          className={styles.reset}
          onClick={() => {
            change(household);
          }}
        >
          {t('scale.household', { servings: household })}
        </button>
      )}
    </div>
  );
}

function Multiples({ factor, onChange }: { factor: number; onChange: (scale: Scale) => void }) {
  const name = useId();
  return (
    <fieldset className={styles.multiples}>
      <legend>{t('scale.factor')}</legend>
      {FACTORS.map(([value, key]) => (
        <label key={key}>
          <input
            type="radio"
            name={name}
            checked={value === factor}
            onChange={() => {
              onChange({ servings: null, factor: value });
            }}
          />
          {t(`scale.factor.${key}`)}
        </label>
      ))}
    </fieldset>
  );
}
