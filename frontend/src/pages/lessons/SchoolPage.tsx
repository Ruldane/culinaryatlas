import { useState } from 'react';

import { Button } from '@/components/ui/Button';
import { GestureDialog } from '@/features/gestures/GestureDialog';
import { GestureScene } from '@/features/gestures/GestureScene';
import { useGestures } from '@/features/gestures/useGestures';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { t } from '@/i18n';

import styles from './school.module.css';

/** All the gestures on the wall of the classroom. */
export function SchoolPage() {
  const gestures = useGestures();
  const [open, setOpen] = useState<string>();
  const gesture = gestures.find(({ id }) => id === open);
  return (
    <ToolPage
      tool="school"
      title={t('school.title')}
      text={t('school.text')}
      className={styles.page}
    >
      <ul>
        {gestures.map(({ id, name, what }) => (
          <li key={id}>
            <Button
              variant="secondary"
              onClick={() => {
                setOpen(id);
              }}
            >
              <GestureScene id={id} />
              <strong>{name}</strong>
              <span>{what}</span>
            </Button>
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
    </ToolPage>
  );
}
