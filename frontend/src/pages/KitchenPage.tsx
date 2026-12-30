import { Page } from '@/components/ui/Page';
import { PageHeader } from '@/components/ui/PageHeader';
import { RequireUser } from '@/features/accounts/RequireUser';
import { GROUPS, OFFICE, WONDERS } from '@/features/kitchen/map';
import { Rooms } from '@/features/kitchen/Rooms';
import { useView, ViewChoice } from '@/features/kitchen/ViewChoice';
import { t } from '@/i18n';

import styles from './KitchenPage.module.css';
import { KitchenToday } from './KitchenToday';

/** Everything that belongs to one person, by what they come to do. */
export function KitchenPage() {
  const [view, setView] = useView();
  return (
    <RequireUser>
      {(user) => (
        <Page title={t('kitchen.title')}>
          <PageHeader
            title={t('kitchen.title')}
            text={t('kitchen.text')}
            actions={<ViewChoice view={view} onChoose={setView} />}
          />
          <KitchenToday />
          <div className={styles.groups}>
            {GROUPS.map(({ name, rooms }) => (
              <Rooms
                key={name}
                title={t(`kitchen.group.${name}`)}
                text={t(`kitchen.group.${name}.text`)}
                tone={name}
                rooms={rooms}
                view={view}
              />
            ))}
            {user.role === 'administrator' && (
              <Rooms title={t('kitchen.office')} tone="office" rooms={OFFICE} view={view} />
            )}
          </div>
          <Rooms
            title={t('kitchen.group.wonders')}
            tone="wonders"
            rooms={WONDERS}
            view="list"
            shape="tiles"
          />
        </Page>
      )}
    </RequireUser>
  );
}
