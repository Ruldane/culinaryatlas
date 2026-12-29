import { useState } from 'react';

import { t } from '@/i18n';
import { readStored, store } from '@/lib/stored';

import type { View } from './Rooms';
import styles from './ViewChoice.module.css';

const VIEWS = ['pictures', 'list'] as const satisfies readonly View[];

/** One choice for every page of doors, kept in this browser. */
export function useView() {
  const [view, setView] = useState<View>(
    readStored('kitchen-view') === 'list' ? 'list' : 'pictures',
  );
  const choose = (wanted: View) => {
    setView(wanted);
    store('kitchen-view', wanted);
  };
  return [view, choose] as const;
}

interface ViewChoiceProps {
  view: View;
  onChoose: (view: View) => void;
}

/** Two halves of one switch: pictures, or a list. */
export function ViewChoice({ view, onChoose }: ViewChoiceProps) {
  return (
    <div role="group" aria-label={t('kitchen.view')} className={styles.views}>
      {VIEWS.map((name) => (
        <button
          key={name}
          type="button"
          aria-pressed={view === name}
          onClick={() => {
            onChoose(name);
          }}
        >
          {t(`kitchen.view.${name}`)}
        </button>
      ))}
    </div>
  );
}
