import { useState } from 'react';

import { t } from '@/i18n';

import { Button } from './Button';
import styles from './ConfirmButton.module.css';
import { focusOnShow } from './focus';

interface ConfirmButtonProps {
  label: string;
  /** What will be lost, asked before it is. */
  question: string;
  confirmLabel: string;
  onConfirm: () => void;
}

/** A button that asks once more. For what cannot be undone. */
export function ConfirmButton({ label, question, confirmLabel, onConfirm }: ConfirmButtonProps) {
  const [asking, setAsking] = useState(false);
  if (!asking) {
    return (
      <Button
        variant="secondary"
        onClick={() => {
          setAsking(true);
        }}
      >
        {label}
      </Button>
    );
  }
  return (
    <div className={styles.question} role="group" aria-label={question}>
      <p>{question}</p>
      <Button onClick={onConfirm}>{confirmLabel}</Button>
      {/* The safe answer has the focus. */}
      <Button
        variant="secondary"
        ref={focusOnShow}
        onClick={() => {
          setAsking(false);
        }}
      >
        {t('confirm.keep')}
      </Button>
    </div>
  );
}
