import { useState } from 'react';

import { PageTitle } from '@/components/ui/PageTitle';
import { GestureDialog } from '@/features/gestures/GestureDialog';
import { GestureScene } from '@/features/gestures/GestureScene';
import { useGestures } from '@/features/gestures/useGestures';
import { HowItWorks } from '@/features/help/HowItWorks';
import { t } from '@/i18n';

import styles from './school.module.css';

/** All the gestures on the wall of the classroom. */
export function SchoolPage() {
  const gestures = useGestures();
  const [open, setOpen] = useState<string>();
  const gesture = gestures.find(({ id }) => id === open);
  return (
    <div className={styles.page}>
      <PageTitle>{t('school.title')}</PageTitle>
      <header>
        <h1>{t('school.title')}</h1>
        <HowItWorks tool="school" />
        <p>{t('school.text')}</p>
      </header>
      <ul>
        {gestures.map(({ id, name, what }) => (
          <li key={id}>
            <button
              type="button"
              className="quiet"
              onClick={() => {
                setOpen(id);
              }}
            >
              <GestureScene id={id} />
              <strong>{name}</strong>
              <span>{what}</span>
            </button>
          </li>
        ))}
      </ul>
      {gesture && (
        <GestureDialog
          gesture={gesture}
          onClose={() => {
            setOpen(undefined);
          }}
        />
      )}
    </div>
  );
}
