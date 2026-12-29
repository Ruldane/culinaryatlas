import { t } from '@/i18n';

import styles from './homes.module.css';

const SHARED = ['pantry', 'plan', 'lists'] as const;
const OWN = ['limits', 'journal', 'messages', 'leaving'] as const;

/** The two sides of a shared home. It stands before every yes. */
export function WhoSeesWhat() {
  return (
    <div className={styles.sides}>
      <section aria-labelledby="shared-title">
        <h2 id="shared-title">{t('homes.shared')}</h2>
        <ul>
          {SHARED.map((name) => (
            <li key={name}>{t(`homes.shared.${name}`)}</li>
          ))}
        </ul>
      </section>
      <section aria-labelledby="own-title">
        <h2 id="own-title">{t('homes.own')}</h2>
        <ul>
          {OWN.map((name) => (
            <li key={name}>{t(`homes.own.${name}`)}</li>
          ))}
        </ul>
      </section>
    </div>
  );
}
