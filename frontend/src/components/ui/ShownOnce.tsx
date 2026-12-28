import { useState } from 'react';

import { t } from '@/i18n';

import styles from './ShownOnce.module.css';

/** A secret that the server will never show again, with a button to copy it. */
export function ShownOnce({ text, secret }: { text: string; secret: string }) {
  const [copied, setCopied] = useState(false);
  return (
    <div className={styles.box} role="status">
      <p>{text}</p>
      <code>{secret}</code>
      <button
        type="button"
        className="quiet"
        onClick={() => {
          void navigator.clipboard.writeText(secret).then(() => {
            setCopied(true);
          });
        }}
      >
        {t(copied ? 'secret.copied' : 'secret.copy')}
      </button>
    </div>
  );
}
