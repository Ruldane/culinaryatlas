import { t } from '@/i18n';
import type { Gesture } from '@/lib/api';

import { GestureScene } from './GestureScene';
import styles from './gestures.module.css';

/** The drawing, what it is, three movements and one warning. */
export function GestureLesson({ gesture, titleId }: { gesture: Gesture; titleId?: string }) {
  return (
    <div className={styles.lesson}>
      <div className={styles.stage}>
        <GestureScene id={gesture.id} />
      </div>
      <h2 id={titleId}>{gesture.name}</h2>
      <p>{gesture.what}</p>
      <ol>
        {gesture.how.map((movement) => (
          <li key={movement}>{movement}</li>
        ))}
      </ol>
      <p className={styles.watch}>
        <strong>{t('gesture.watch')}</strong> {gesture.watch}
      </p>
    </div>
  );
}
