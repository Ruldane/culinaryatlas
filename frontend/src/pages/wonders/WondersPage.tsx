import { PageTitle } from '@/components/ui/PageTitle';
import { Rooms } from '@/features/kitchen/Rooms';
import { WONDERS } from '@/features/kitchen/wonders';
import { t } from '@/i18n';

import styles from './wonders.module.css';

/** The ten little wonders, one click from every page. */
export function WondersPage() {
  return (
    <div className={styles.page}>
      <PageTitle>{t('kitchen.group.wonders')}</PageTitle>
      <Rooms title={t('kitchen.group.wonders')} rooms={WONDERS} heading="h1" />
    </div>
  );
}
