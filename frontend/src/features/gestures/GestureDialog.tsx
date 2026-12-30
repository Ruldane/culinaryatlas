import { useEffect, useId, useRef } from 'react';
import { createPortal } from 'react-dom';

import { Button } from '@/components/ui/Button';
import { language, t } from '@/i18n';
import type { Gesture } from '@/lib/api';

import { GestureLesson } from './GestureLesson';
import styles from './gestures.module.css';

interface GestureDialogProps {
  gesture: Gesture;
  onClose: () => void;
}

/** One gesture, over the recipe. Closing it gives the focus back to the word. */
export function GestureDialog({ gesture, onClose }: GestureDialogProps) {
  const dialog = useRef<HTMLDialogElement>(null);
  const id = useId();
  useEffect(() => {
    const box = dialog.current;
    if (!box) return;
    box.showModal();
    // The dark around it closes it, as Escape does.
    const leave = ({ target }: MouseEvent) => {
      if (target === box) box.close();
    };
    // The arrows turn the pages of the recipe behind it.
    const keep = (event: KeyboardEvent) => {
      event.stopPropagation();
    };
    box.addEventListener('click', leave);
    box.addEventListener('keydown', keep);
    return () => {
      box.removeEventListener('click', leave);
      box.removeEventListener('keydown', keep);
      box.close();
    };
  }, []);
  // Outside of the text: a window can not stand inside a paragraph.
  return createPortal(
    <dialog
      ref={dialog}
      lang={language}
      aria-labelledby={id}
      className={styles.dialog}
      onClose={onClose}
    >
      <div>
        <GestureLesson gesture={gesture} titleId={id} />
        <Button onClick={onClose}>{t('gesture.close')}</Button>
      </div>
    </dialog>,
    document.body,
  );
}
