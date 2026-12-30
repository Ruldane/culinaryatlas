import { Button } from '@/components/ui/Button';
import { Notice } from '@/components/ui/Notice';
import { t } from '@/i18n';

/** Shown when a page crashes. The cause stays in the console. */
export function RouteError() {
  return (
    <main>
      <Notice title={t('error.title')} text={t('error.text')}>
        <Button
          onClick={() => {
            window.location.reload();
          }}
        >
          {t('error.reload')}
        </Button>
      </Notice>
    </main>
  );
}
