import { Link } from 'react-router';

import { PageTitle } from '@/components/ui/PageTitle';
import { RequireUser } from '@/features/accounts/RequireUser';
import { FoodPicture } from '@/features/pictures/FoodPicture';
import type { Food } from '@/features/pictures/foods';
import { t } from '@/i18n';

import styles from './KitchenPage.module.css';

type Room = readonly [path: string, name: string, text: string, drawing: Food];

/** Everything that belongs to one person, as the lines of a menu. */
const ROOMS = [
  ['/assistant', t('kitchen.assistant'), t('kitchen.assistant.text'), 'mushroom'],
  ['/family', t('kitchen.family'), t('kitchen.family.text'), 'egg'],
  ['/match', t('kitchen.match'), t('kitchen.match.text'), 'tomato'],
  ['/pantry', t('kitchen.pantry'), t('kitchen.pantry.text'), 'honey'],
  ['/plan', t('kitchen.plan'), t('kitchen.plan.text'), 'rice'],
  ['/waste', t('kitchen.waste'), t('kitchen.waste.text'), 'banana'],
  ['/next-buys', t('kitchen.nextBuys'), t('kitchen.nextBuys.text'), 'lemon'],
  ['/table', t('kitchen.table'), t('kitchen.table.text'), 'noodles'],
  ['/shopping', t('kitchen.shopping'), t('kitchen.shopping.text'), 'carrot'],
  ['/discover', t('kitchen.discover'), t('kitchen.discover.text'), 'chili'],
  ['/journal', t('kitchen.journal'), t('kitchen.journal.text'), 'bread'],
  ['/passport', t('kitchen.passport'), t('kitchen.passport.text'), 'coconut'],
  ['/saved', t('kitchen.saved'), t('kitchen.saved.text'), 'fruit'],
  ['/feed', t('kitchen.feed'), t('kitchen.feed.text'), 'cheese'],
  ['/messages', t('kitchen.messages'), t('kitchen.messages.text'), 'shell'],
  ['/studio', t('kitchen.studio'), t('kitchen.studio.text'), 'wheat'],
  ['/preferences', t('kitchen.preferences'), t('kitchen.preferences.text'), 'salt'],
] as const satisfies readonly Room[];

const OFFICE = [
  ['/admin/reviews', t('kitchen.reviews'), t('kitchen.reviews.text'), 'fish'],
  ['/admin/moderation', t('kitchen.moderation'), t('kitchen.moderation.text'), 'onion'],
  ['/admin/imports', t('kitchen.imports'), t('kitchen.imports.text'), 'corn'],
  ['/admin/invitations', t('kitchen.invitations'), t('kitchen.invitations.text'), 'cocoa'],
  ['/admin/status', t('kitchen.status'), t('kitchen.status.text'), 'oil'],
] as const satisfies readonly Room[];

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

function Rooms({ rooms }: { rooms: readonly Room[] }) {
  return (
    <ul className={styles.rooms}>
      {rooms.map(([path, name, text, drawing]) => (
        <li key={path} data-reveal="">
          <FoodPicture food={drawing} className={styles.drawing} />
          <Link to={path}>{name}</Link>
          <p>{text}</p>
        </li>
      ))}
    </ul>
  );
}
