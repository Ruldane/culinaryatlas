import { PageTitle } from '@/components/ui/PageTitle';
import { RequireUser } from '@/features/accounts/RequireUser';
import { type Room, Rooms } from '@/features/kitchen/Rooms';
import { useView, ViewChoice } from '@/features/kitchen/ViewChoice';
import { WONDERS } from '@/features/kitchen/wonders';
import { t } from '@/i18n';

import styles from './KitchenPage.module.css';

/** Everything that belongs to one person, by what they come to do. */
const GROUPS = [
  { name: 'wonders', rooms: WONDERS },
  {
    name: 'cook',
    rooms: [
      ['/assistant', t('kitchen.assistant'), t('kitchen.assistant.text'), 'mushroom'],
      ['/match', t('kitchen.match'), t('kitchen.match.text'), 'tomato'],
      ['/discover', t('kitchen.discover'), t('kitchen.discover.text'), 'chili'],
      ['/table', t('kitchen.table'), t('kitchen.table.text'), 'noodles'],
      ['/school', t('kitchen.school'), t('kitchen.school.text'), 'egg'],
      ['/little-chefs', t('kitchen.littleChefs'), t('kitchen.littleChefs.text'), 'banana'],
    ],
  },
  {
    name: 'home',
    rooms: [
      ['/our-home', t('kitchen.home'), t('kitchen.home.text'), 'bread'],
      ['/vote', t('kitchen.vote'), t('kitchen.vote.text'), 'chili'],
      ['/pantry', t('kitchen.pantry'), t('kitchen.pantry.text'), 'honey'],
      ['/shopping', t('kitchen.shopping'), t('kitchen.shopping.text'), 'carrot'],
      ['/receipt', t('kitchen.receipt'), t('kitchen.receipt.text'), 'oil'],
      ['/plan', t('kitchen.plan'), t('kitchen.plan.text'), 'rice'],
      ['/batch', t('kitchen.batch'), t('kitchen.batch.text'), 'noodles'],
      ['/reminders', t('kitchen.reminders'), t('kitchen.reminders.text'), 'milk'],
      ['/pocket', t('kitchen.pocket'), t('kitchen.pocket.text'), 'shell'],
      ['/waste', t('kitchen.waste'), t('kitchen.waste.text'), 'banana'],
      ['/next-buys', t('kitchen.nextBuys'), t('kitchen.nextBuys.text'), 'lemon'],
    ],
  },
  {
    name: 'book',
    rooms: [
      ['/saved', t('kitchen.saved'), t('kitchen.saved.text'), 'fruit'],
      ['/family', t('kitchen.family'), t('kitchen.family.text'), 'egg'],
      ['/book', t('kitchen.book'), t('kitchen.book.text'), 'bread'],
      ['/journal', t('kitchen.journal'), t('kitchen.journal.text'), 'bread'],
      ['/passport', t('kitchen.passport'), t('kitchen.passport.text'), 'coconut'],
      ['/studio', t('kitchen.studio'), t('kitchen.studio.text'), 'wheat'],
    ],
  },
  {
    name: 'people',
    rooms: [
      ['/feed', t('kitchen.feed'), t('kitchen.feed.text'), 'cheese'],
      ['/messages', t('kitchen.messages'), t('kitchen.messages.text'), 'shell'],
      ['/preferences', t('kitchen.preferences'), t('kitchen.preferences.text'), 'salt'],
    ],
  },
] as const satisfies readonly { name: string; rooms: readonly Room[] }[];

const OFFICE = [
  ['/admin/reviews', t('kitchen.reviews'), t('kitchen.reviews.text'), 'fish'],
  ['/admin/moderation', t('kitchen.moderation'), t('kitchen.moderation.text'), 'onion'],
  ['/admin/imports', t('kitchen.imports'), t('kitchen.imports.text'), 'corn'],
  ['/admin/invitations', t('kitchen.invitations'), t('kitchen.invitations.text'), 'cocoa'],
  ['/admin/status', t('kitchen.status'), t('kitchen.status.text'), 'oil'],
] as const satisfies readonly Room[];

export function KitchenPage() {
  const [view, setView] = useView();
  return (
    <RequireUser>
      {(user) => (
        <div className={styles.page}>
          <PageTitle>{t('kitchen.title')}</PageTitle>
          <header>
            <h1>{t('kitchen.title')}</h1>
            <ViewChoice view={view} onChoose={setView} />
          </header>
          <div className={view === 'list' ? styles.list : styles.pictures}>
            {GROUPS.map(({ name, rooms }) => (
              <Rooms key={name} title={t(`kitchen.group.${name}`)} rooms={rooms} view={view} />
            ))}
            {user.role === 'administrator' && (
              <Rooms title={t('kitchen.office')} rooms={OFFICE} view={view} />
            )}
          </div>
        </div>
      )}
    </RequireUser>
  );
}
