import { Page } from '@/components/ui/Page';
import { PageHeader } from '@/components/ui/PageHeader';
import { WONDERS } from '@/features/kitchen/map';
import { Rooms } from '@/features/kitchen/Rooms';
import { useView, ViewChoice } from '@/features/kitchen/ViewChoice';
import { t } from '@/i18n';

/** The ten little wonders, one click from every page. */
export function WondersPage() {
  const [view, setView] = useView();
  return (
    <Page title={t('kitchen.group.wonders')}>
      <PageHeader
        title={t('kitchen.group.wonders')}
        text={t('wonders.text')}
        actions={<ViewChoice view={view} onChoose={setView} />}
      />
      <Rooms
        title={t('kitchen.group.wonders')}
        tone="wonders"
        rooms={WONDERS}
        view={view}
        shape="tiles"
        titled={false}
      />
    </Page>
  );
}
