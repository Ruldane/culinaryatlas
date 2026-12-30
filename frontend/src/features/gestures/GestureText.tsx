import { useState } from 'react';

import { Button } from '@/components/ui/Button';
import { language, t } from '@/i18n';

import { GestureDialog } from './GestureDialog';
import styles from './gestures.module.css';
import { markGestures } from './marking';
import { useGestures } from './useGestures';

/** A step whose gestures can be touched. The words stay as they are. */
export function GestureText({ text, lang = language }: { text: string; lang?: string }) {
  const known = useGestures(lang);
  const explained = useGestures();
  const [open, setOpen] = useState<string>();
  const gesture = explained.find(({ id }) => id === open);
  return (
    <>
      {markGestures(text, known).map((part, index) =>
        part.gesture ? (
          <Button
            key={index}

            className={styles.word}
            title={t('gesture.show')}
            onClick={() => {
              setOpen(part.gesture);
            }}
          >
            {part.text}
          </Button>
        ) : (
          part.text
        ),
      )}
      {gesture && (
        <GestureDialog
          gesture={gesture}
          onClose={() => {
            setOpen(undefined);
          }}
        />
      )}
    </>
  );
}
