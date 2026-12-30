import { useEffect, useState } from 'react';

import { Button } from '@/components/ui/Button';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { type Language, t } from '@/i18n';

import { canSpeak, type Command, silence, speak } from './speech';
import styles from './VoiceControls.module.css';
import { useListening } from './useListening';

interface VoiceControlsProps {
  /** The words on screen, and their language. */
  text: string;
  lang: Language;
  onMove: (by: 1 | -1) => void;
}

/** Hands in the dough: hear the step, and change it by voice. Both are off at first. */
export function VoiceControls({ text, lang, onMove }: VoiceControlsProps) {
  const [aloud, setAloud] = useState(false);
  const listening = useListening((command: Command) => {
    if (command === 'next') onMove(1);
    if (command === 'back') onMove(-1);
    if (command === 'repeat') speak(text, lang);
    if (command === 'stop') {
      setAloud(false);
      silence();
    }
  });

  useEffect(() => {
    if (aloud) speak(text, lang);
    return silence;
  }, [aloud, text, lang]);

  return (
    <div className={styles.voice}>
      {canSpeak() ? (
        <Button
          variant="secondary"
          aria-pressed={aloud}
          onClick={() => {
            setAloud(!aloud);
          }}
        >
          {t('voice.read')}
        </Button>
      ) : (
        <p>{t('voice.read.none')}</p>
      )}
      {!listening.supported && <p>{t('voice.listen.none')}</p>}
      {listening.supported && listening.on && (
        <Button variant="secondary" onClick={listening.stop}>
          {t('voice.listen.stop')}
        </Button>
      )}
      {listening.supported && !listening.on && (
        <ConfirmButton
          label={t('voice.listen')}
          question={t('voice.listen.question')}
          confirmLabel={t('voice.listen.confirm')}
          onConfirm={listening.start}
        />
      )}
      <p role="status">
        {listening.on &&
          (listening.heard ? t('voice.heard', { words: listening.heard }) : t('voice.listening'))}
      </p>
      {listening.error && <p role="alert">{t(`voice.error.${listening.error}`)}</p>}
    </div>
  );
}
