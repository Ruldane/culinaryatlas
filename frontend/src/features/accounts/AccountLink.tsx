import { Link } from 'react-router';

import { useUnread } from '@/features/community/useCommunity';
import { t } from '@/i18n';

import styles from './AccountLink.module.css';
import { useCurrentUser } from './useSession';

/** Ways to the kitchen and the account in the header. Nothing shows until the answer is known. */
export function AccountLink() {
  const user = useCurrentUser();
  if (user === undefined) return null;
  return user ? (
    <>
      <Link to="/kitchen">{t('nav.kitchen')}</Link>
      <NewsLink />
      <Link to="/account">{user.display_name}</Link>
    </>
  ) : (
    <Link to="/sign-in">{t('nav.signIn')}</Link>
  );
}

/** The number is what a person looks for, so it is part of the name of the link. */
function NewsLink() {
  const count = useUnread() ?? 0;
  if (count === 0) return <Link to="/news">{t('nav.news')}</Link>;
  return (
    <Link to="/news" aria-label={t('nav.news.waiting', { count })}>
      {t('nav.news')} <span className={styles.count}>{count > 99 ? '99+' : count}</span>
    </Link>
  );
}
