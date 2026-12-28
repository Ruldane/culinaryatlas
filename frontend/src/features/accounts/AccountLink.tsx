import { Link } from 'react-router';

import { t } from '@/i18n';

import { useCurrentUser } from './useSession';

/** Ways to the studio and the account in the header. Nothing shows until the answer is known. */
export function AccountLink() {
  const user = useCurrentUser();
  if (user === undefined) return null;
  return user ? (
    <>
      <Link to="/studio">{t('nav.studio')}</Link>
      <Link to="/account">{user.display_name}</Link>
    </>
  ) : (
    <Link to="/sign-in">{t('nav.signIn')}</Link>
  );
}
