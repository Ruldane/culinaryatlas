import { Link } from 'react-router';

import { useCurrentUser } from '@/features/accounts/useSession';
import { useUnread } from '@/features/community/useCommunity';
import { t } from '@/i18n';

import styles from './AccountLink.module.css';
import { PlaceDrawing } from './PlaceDrawing';

/** Ways to the news and the account. Nothing shows until the answer is known. */
export function AccountLink() {
  const user = useCurrentUser();
  if (user === undefined) return null;
  return user ? (
    <>
      <NewsLink />
      <Link to="/account" className={styles.account}>
        <span className={styles.initial} aria-hidden="true">
          {user.display_name.trim().charAt(0).toUpperCase()}
        </span>
        <span className={styles.name}>{user.display_name}</span>
      </Link>
    </>
  ) : (
    <Link to="/sign-in">{t('nav.signIn')}</Link>
  );
}

/** The number is what a person looks for, so it is part of the name of the link. */
function NewsLink() {
  const count = useUnread() ?? 0;
  const label = count === 0 ? t('nav.news') : t('nav.news.waiting', { count });
  return (
    <Link to="/news" aria-label={label} title={t('nav.news')} className={styles.news}>
      <PlaceDrawing place="news" className={styles.bell} />
      {count > 0 && <span className={styles.count}>{count > 99 ? '99+' : count}</span>}
    </Link>
  );
}
