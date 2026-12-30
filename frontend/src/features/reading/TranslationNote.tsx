import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { language, t } from '@/i18n';

import styles from './reading.module.css';
import type { Reading } from './useReading';

/** Say who wrote the words on screen, and give the other version. */
export function TranslationNote({ reading }: { reading: Reading }) {
  const { translation, textLanguage, ask, setWantsOriginal } = reading;
  if (!translation) return null;
  const { status, may_ask } = translation;
  const shown = textLanguage === language;
  return (
    <div className={styles.note} role="status">
      {status === 'succeeded' && (
        <>
          {shown && <p>{t('translate.done')}</p>}
          <Button
            variant="secondary"
            onClick={() => {
              setWantsOriginal(shown);
            }}
          >
            {t(shown ? 'translate.original' : 'translate.translated')}
          </Button>
        </>
      )}
      {(status === 'queued' || status === 'running') && <p>{t('translate.waiting')}</p>}
      {status === 'none' && !may_ask && <p>{t('translate.none')}</p>}
      {status === 'failed' && <p>{t('translate.failed')}</p>}
      {(status === 'none' || status === 'failed') && may_ask && (
        <Button
          variant="secondary"
          aria-disabled={ask.isPending}
          onClick={() => {
            if (!ask.isPending) ask.mutate();
          }}
        >
          {t(status === 'none' ? 'translate.ask' : 'translate.again')}
        </Button>
      )}
      {ask.error && <p role="alert">{describeProblem(ask.error)}</p>}
    </div>
  );
}
