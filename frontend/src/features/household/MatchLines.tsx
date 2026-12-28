import { joinNames, t } from '@/i18n';
import type { Match } from '@/lib/api';

import styles from './MatchLines.module.css';

/** What is at hand for a recipe, and what is missing. */
export function MatchLines({ match }: { match: Match }) {
  const { have, missing, staples, unchecked } = match;
  return (
    <div className={styles.match}>
      <p>{t('match.you', { names: joinNames(have) })}</p>
      <p>
        <strong>
          {missing.length > 0
            ? t('match.missing', { names: joinNames(missing) })
            : t('match.complete')}
        </strong>
      </p>
      {staples.length > 0 && <p>{t('match.staples', { names: joinNames(staples) })}</p>}
      {unchecked.length > 0 && <p>{t('match.unchecked', { names: joinNames(unchecked) })}</p>}
    </div>
  );
}
