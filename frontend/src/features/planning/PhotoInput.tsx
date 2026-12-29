import { useId } from 'react';

import { hasMessage, t } from '@/i18n';

import styles from './PhotoInput.module.css';

interface PhotoInputProps {
  label: string;
  onFile: (file: File) => void;
}

/** Choose a photo, or take one with a phone. */
export function PhotoInput({ label, onFile }: PhotoInputProps) {
  const id = useId();
  return (
    <div className={styles.photo}>
      <label htmlFor={id}>{label}</label>
      <input
        id={id}
        type="file"
        accept="image/jpeg,image/png,image/webp"
        onChange={(event) => {
          const [file] = event.target.files ?? [];
          // The same file can be chosen again after a problem.
          event.target.value = '';
          if (file) onFile(file);
        }}
      />
    </div>
  );
}

export const isRead = (status?: string) => status === 'succeeded' || status === 'failed';

/** Why a photo could not be read. */
export function describeReason(code: string | null): string {
  const key = `problem.${code ?? ''}`;
  return hasMessage(key) ? t(key) : t('problem.unexpected');
}
