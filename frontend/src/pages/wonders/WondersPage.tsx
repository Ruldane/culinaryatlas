import { PageTitle } from '@/components/ui/PageTitle';
import { Rooms } from '@/features/kitchen/Rooms';
import { useView, ViewChoice } from '@/features/kitchen/ViewChoice';
import { WONDERS } from '@/features/kitchen/wonders';
import { t } from '@/i18n';

import styles from './wonders.module.css';

/** The ten little wonders, one click from every page. */
export function WondersPage() {
  const [view, setView] = useView();
  return (
    <div className={styles.page}>
      <PageTitle>{t('kitchen.group.wonders')}</PageTitle>
      <header>
        <h1>{t('kitchen.group.wonders')}</h1>
        <ViewChoice view={view} onChoose={setView} />
      </header>
      <Rooms title={t('kitchen.group.wonders')} rooms={WONDERS} view={view} titled={false} />
    </div>
  );
}
