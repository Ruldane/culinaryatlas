import { t } from '@/i18n';
import type { NoteOutput } from '@/lib/api';

import styles from './kitchenHelp.module.css';

/** Warnings of the site. They come from fixed rules, and the model cannot remove them. */
export function SafetyNotes({ notes }: { notes: NoteOutput[] }) {
  if (notes.length === 0) return null;
  return (
    <aside className={styles.safety} aria-label={t('assistant.safety')}>
      <ul>
        {notes.map((note) => (
          <li key={note}>{t(`assistant.note.${note}`)}</li>
        ))}
      </ul>
    </aside>
  );
}
