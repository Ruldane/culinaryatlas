import { useState } from 'react';
import { Link } from 'react-router';

import { PageTitle } from '@/components/ui/PageTitle';
import { RequireUser } from '@/features/accounts/RequireUser';
import { FoodPicture } from '@/features/pictures/FoodPicture';
import type { Food } from '@/features/pictures/foods';
import { t } from '@/i18n';
import { readStored, store } from '@/lib/stored';

import styles from './KitchenPage.module.css';

type Room = readonly [path: string, name: string, text: string, drawing: Food];

/** Everything that belongs to one person, by what they come to do. */
const GROUPS = [
  {
    name: 'cook',
    rooms: [
      ['/assistant', t('kitchen.assistant'), t('kitchen.assistant.text'), 'mushroom'],
      ['/match', t('kitchen.match'), t('kitchen.match.text'), 'tomato'],
      ['/discover', t('kitchen.discover'), t('kitchen.discover.text'), 'chili'],
      ['/table', t('kitchen.table'), t('kitchen.table.text'), 'noodles'],
    ],
  },
  {
    name: 'home',
    rooms: [
      ['/pantry', t('kitchen.pantry'), t('kitchen.pantry.text'), 'honey'],
      ['/shopping', t('kitchen.shopping'), t('kitchen.shopping.text'), 'carrot'],
      ['/plan', t('kitchen.plan'), t('kitchen.plan.text'), 'rice'],
      ['/waste', t('kitchen.waste'), t('kitchen.waste.text'), 'banana'],
      ['/next-buys', t('kitchen.nextBuys'), t('kitchen.nextBuys.text'), 'lemon'],
    ],
  },
  {
    name: 'book',
    rooms: [
      ['/saved', t('kitchen.saved'), t('kitchen.saved.text'), 'fruit'],
      ['/family', t('kitchen.family'), t('kitchen.family.text'), 'egg'],
      ['/journal', t('kitchen.journal'), t('kitchen.journal.text'), 'bread'],
      ['/passport', t('kitchen.passport'), t('kitchen.passport.text'), 'coconut'],
      ['/studio', t('kitchen.studio'), t('kitchen.studio.text'), 'wheat'],
    ],
  },
  {
    name: 'wonders',
    rooms: [['/dinners', t('kitchen.dinners'), t('kitchen.dinners.text'), 'noodles']],
  },
  {
    name: 'people',
    rooms: [
      ['/feed', t('kitchen.feed'), t('kitchen.feed.text'), 'cheese'],
      ['/messages', t('kitchen.messages'), t('kitchen.messages.text'), 'shell'],
      ['/preferences', t('kitchen.preferences'), t('kitchen.preferences.text'), 'salt'],
      ['/postcards', t('kitchen.postcards'), t('kitchen.postcards.text'), 'fruit'],
      ['/time', t('kitchen.time'), t('kitchen.time.text'), 'bread'],
      ['/lost-dish', t('kitchen.memories'), t('kitchen.memories.text'), 'mushroom'],
      ['/journey', t('kitchen.journey'), t('kitchen.journey.text'), 'noodles'],
      ['/duels', t('kitchen.duels'), t('kitchen.duels.text'), 'eggplant'],
      ['/weather', t('kitchen.weather'), t('kitchen.weather.text'), 'lemon'],
      ['/restaurant', t('kitchen.suppers'), t('kitchen.suppers.text'), 'bread'],
      ['/ghost', t('kitchen.ghosts'), t('kitchen.ghosts.text'), 'milk'],
      ['/capsules', t('kitchen.capsules'), t('kitchen.capsules.text'), 'honey'],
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

type View = 'pictures' | 'list';
const VIEWS = ['pictures', 'list'] as const satisfies readonly View[];

export function KitchenPage() {
  const [view, setView] = useState<View>(
    readStored('kitchen-view') === 'list' ? 'list' : 'pictures',
  );
  return (
    <RequireUser>
      {(user) => (
        <div className={styles.page}>
          <PageTitle>{t('kitchen.title')}</PageTitle>
          <header>
            <h1>{t('kitchen.title')}</h1>
            <div role="group" aria-label={t('kitchen.view')} className={styles.views}>
              {VIEWS.map((name) => (
                <button
                  key={name}
                  type="button"
                  aria-pressed={view === name}
                  onClick={() => {
                    setView(name);
                    store('kitchen-view', name);
                  }}
                >
                  {t(`kitchen.view.${name}`)}
                </button>
              ))}
            </div>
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

interface RoomsProps {
  title: string;
  rooms: readonly Room[];
  view: View;
}

function Rooms({ title, rooms, view }: RoomsProps) {
  return (
    <section aria-label={title}>
      <h2>{title}</h2>
      <ul className={styles.rooms}>
        {rooms.map(([path, name, text, drawing]) => (
          <li key={path}>
            <FoodPicture food={drawing} className={styles.drawing} />
            <Link to={path}>{name}</Link>
            {view === 'pictures' && <p>{text}</p>}
          </li>
        ))}
      </ul>
    </section>
  );
}
