import { Button } from '@/components/ui/Button';
import { writeCountdown } from '@/features/dinners/clock';
import { t } from '@/i18n';

import { Sound } from './Sound';
import { canRecord, LONGEST, useRecorder } from './useRecorder';
import styles from './VoiceField.module.css';

interface VoiceFieldProps {
  voice: Blob | undefined;
  onChange: (voice: Blob | undefined) => void;
}

/** Record a voice, hear it, or start again. */
export function VoiceField({ voice, onChange }: VoiceFieldProps) {
  const { state, seconds, start, stop } = useRecorder(onChange);
  if (!canRecord()) return <p>{t('capsule.voice.cannot')}</p>;
  return (
    <div className={styles.voice} role="group" aria-label={t('capsule.voice')}>
      <p>
        <strong>{t('capsule.voice')}</strong>
        <small>{t('capsule.voice.hint')}</small>
      </p>
      {state === 'recording' ? (
        <>
          <span className={styles.wave} aria-hidden="true">
            <i />
            <i />
            <i />
            <i />
            <i />
          </span>
          <span>
            {t('capsule.voice.time', {
              past: writeCountdown(seconds),
              most: writeCountdown(LONGEST),
            })}
          </span>
          <Button onClick={stop}>{t('capsule.voice.stop')}</Button>
        </>
      ) : (
        <>
          {voice && <Sound voice={voice} label={t('capsule.voice.yours')} />}
          <Button
            variant="secondary"
            onClick={() => {
              void start();
            }}
          >
            {t(voice ? 'capsule.voice.again' : 'capsule.voice.start')}
          </Button>
          {voice && (
            <Button
              variant="secondary"
              onClick={() => {
                onChange(undefined);
              }}
            >
              {t('capsule.voice.without')}
            </Button>
          )}
        </>
      )}
      {state === 'refused' && <p role="alert">{t('capsule.voice.refused')}</p>}
    </div>
  );
}
