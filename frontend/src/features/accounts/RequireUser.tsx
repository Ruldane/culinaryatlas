import type { ReactNode } from 'react';
import { Link, Navigate, useLocation } from 'react-router';

import { Notice } from '@/components/ui/Notice';
import { Waiting } from '@/components/ui/Waiting';
import { t } from '@/i18n';
import type { Me } from '@/lib/api';

import { useCurrentUser } from './useSession';

interface RequireUserProps {
  administrator?: boolean;
  children: (user: Me) => ReactNode;
}

/** Ask for a sign-in before showing a page. The API checks again on every request. */
export function RequireUser({ administrator = false, children }: RequireUserProps) {
  const user = useCurrentUser();
  const { pathname, search, hash } = useLocation();
  if (user === undefined) return <Waiting />;
  if (user === null)
    return <Navigate to="/sign-in" replace state={{ from: pathname + search + hash }} />;
  if (administrator && user.role !== 'administrator') {
    return <Notice title={t('forbidden.title')} text={t('forbidden.text')} />;
  }
  if (administrator && user.needs_second_factor) {
    return (
      <Notice title={t('forbidden.second.title')} text={t('forbidden.second.text')}>
        <Link to="/account/security">{t('forbidden.second.go')}</Link>
      </Notice>
    );
  }
  return children(user);
}
