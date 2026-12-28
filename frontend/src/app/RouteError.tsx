import { Notice } from '@/components/ui/Notice';
import { t } from '@/i18n';

/** Shown when a page crashes. The cause stays in the console. */
export function RouteError() {
  return (
    <main>
      <Notice title={t('error.title')} text={t('error.text')}>
        <button
          type="button"
          onClick={() => {
            window.location.reload();
          }}
        >
          {t('error.reload')}
        </button>
      </Notice>
    </main>
  );
}
