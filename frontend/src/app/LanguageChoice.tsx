import { Button } from '@/components/ui/Button';
import { chooseLanguage, language, LANGUAGES, t } from '@/i18n';

import styles from './LanguageChoice.module.css';

/** The other languages, each written in its own. */
export function LanguageChoice() {
  return (
    <div className={styles.choice} role="group" aria-label={t('language.label')}>
      {LANGUAGES.map(([code, name]) => (
        <Button
          variant="plain"
          key={code}

          lang={code}
          aria-pressed={code === language}
          onClick={() => {
            if (code !== language) chooseLanguage(code);
          }}
        >
          {name}
        </Button>
      ))}
    </div>
  );
}
