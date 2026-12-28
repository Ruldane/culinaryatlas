import { Link } from 'react-router';

import { PageTitle } from '@/components/ui/PageTitle';
import { RequireUser } from '@/features/accounts/RequireUser';
import { t } from '@/i18n';

import styles from './KitchenPage.module.css';

/** Everything that belongs to one person, as the lines of a menu. */
const ROOMS = [
  ['/assistant', t('kitchen.assistant'), t('kitchen.assistant.text')],
  ['/match', t('kitchen.match'), t('kitchen.match.text')],
  ['/pantry', t('kitchen.pantry'), t('kitchen.pantry.text')],
  ['/plan', t('kitchen.plan'), t('kitchen.plan.text')],
  ['/shopping', t('kitchen.shopping'), t('kitchen.shopping.text')],
  ['/discover', t('kitchen.discover'), t('kitchen.discover.text')],
  ['/saved', t('kitchen.saved'), t('kitchen.saved.text')],
  ['/feed', t('kitchen.feed'), t('kitchen.feed.text')],
  ['/messages', t('kitchen.messages'), t('kitchen.messages.text')],
  ['/studio', t('kitchen.studio'), t('kitchen.studio.text')],
  ['/preferences', t('kitchen.preferences'), t('kitchen.preferences.text')],
] as const;

const OFFICE = [
  ['/admin/reviews', t('kitchen.reviews'), t('kitchen.reviews.text')],
  ['/admin/moderation', t('kitchen.moderation'), t('kitchen.moderation.text')],
  ['/admin/imports', t('kitchen.imports'), t('kitchen.imports.text')],
  ['/admin/invitations', t('kitchen.invitations'), t('kitchen.invitations.text')],
  ['/admin/status', t('kitchen.status'), t('kitchen.status.text')],
] as const;

export function KitchenPage() {
  return (
    <RequireUser>
      {(user) => (
        <div className={styles.page}>
          <PageTitle>{t('kitchen.title')}</PageTitle>
          <h1>{t('kitchen.title')}</h1>
          <Rooms rooms={ROOMS} />
          {user.role === 'administrator' && (
            <section aria-labelledby="office-title">
              <h2 id="office-title">{t('kitchen.office')}</h2>
              <Rooms rooms={OFFICE} />
            </section>
          )}
        </div>
      )}
    </RequireUser>
  );
}

function Rooms({ rooms }: { rooms: readonly (readonly [string, string, string])[] }) {
  return (
    <ul className={styles.rooms}>
      {rooms.map(([path, name, text]) => (
        <li key={path}>
          <Link to={path}>{name}</Link>
          <p>{text}</p>
        </li>
      ))}
    </ul>
  );
}
