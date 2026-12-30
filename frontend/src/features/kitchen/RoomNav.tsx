import { useEffect, useRef } from 'react';
import { Link, useLocation } from 'react-router';

import { useCurrentUser } from '@/features/accounts/useSession';
import { t } from '@/i18n';

import { placeAt } from './map';
import styles from './RoomNav.module.css';
import tones from './tones.module.css';

/** Where a tool stands: the way back to all of them, and its neighbors one click away. */
export function RoomNav() {
  const user = useCurrentUser();
  const { pathname } = useLocation();
  const place = placeAt(pathname);
  const current = useRef<HTMLAnchorElement>(null);

  useEffect(() => {
    // On a phone the line scrolls: the place where the person stands comes into sight.
    const line = current.current?.closest('ul');
    if (line && current.current)
      line.scrollLeft = current.current.offsetLeft - line.clientWidth / 3;
  }, [pathname]);

  if (!place) return null;
  const { tone, rooms, room } = place;
  if (tone === 'wonders') {
    return (
      <nav aria-label={t('kitchen.group.wonders')} className={styles.nav}>
        <Link to="/wonders" className={styles.back}>
          {t('kitchen.back.wonders')}
        </Link>
      </nav>
    );
  }
  if (!user) return null;
  const name = t(tone === 'office' ? 'kitchen.office' : `kitchen.group.${tone}`);
  return (
    <nav aria-label={name} className={`${styles.nav ?? ''} ${tones[tone] ?? ''}`}>
      <Link to="/kitchen" className={styles.back}>
        {t('kitchen.back')}
      </Link>
      <span className={styles.group} aria-hidden="true">
        {name}
      </span>
      <ul>
        {rooms.map(([path, label]) => (
          <li key={path}>
            <Link
              to={path}
              ref={path === room[0] ? current : undefined}
              aria-current={path === room[0] ? 'page' : undefined}
            >
              {label}
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}
