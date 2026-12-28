import { Link } from 'react-router';

import { t } from '@/i18n';

import { useCurrentUser } from './useSession';

/** Way to the account in the header. It keeps its place empty until the answer is known. */
export function AccountLink() {
  const user = useCurrentUser();
  if (user === undefined) return null;
  return user ? (
    <Link to="/account">{user.display_name}</Link>
  ) : (
    <Link to="/sign-in">{t('nav.signIn')}</Link>
  );
}
