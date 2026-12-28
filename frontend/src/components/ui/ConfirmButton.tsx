import { useState } from 'react';

import { t } from '@/i18n';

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
      <button
        type="button"
        className="quiet"
        onClick={() => {
          setAsking(true);
        }}
      >
        {label}
      </button>
    );
  }
  return (
    <div className={styles.question} role="group" aria-label={question}>
      <p>{question}</p>
      <button type="button" onClick={onConfirm}>
        {confirmLabel}
      </button>
      {/* The safe answer has the focus. */}
      <button
        type="button"
        className="quiet"
        ref={focusOnShow}
        onClick={() => {
          setAsking(false);
        }}
      >
        {t('confirm.keep')}
      </button>
    </div>
  );
}
