import type { Ref } from 'react';

import { Button } from '@/components/ui/Button';
import { t } from '@/i18n';

import { HelpWords } from './HelpWords';
import styles from './ToolHelp.module.css';
import type { Tool } from './tools';

interface HelpButtonProps {
  ref: Ref<HTMLButtonElement>;
  open: boolean;
  /** The id of the words that it shows. */
  controls: string;
  onToggle: () => void;
}

/** Shows the words about a tool, or puts them away. */
export function HelpButton({ ref, open, controls, onToggle }: HelpButtonProps) {
  return (
    <Button
      ref={ref}
      variant="secondary"
      aria-expanded={open}
      aria-controls={controls}
      onClick={onToggle}
    >
      <span className={styles.mark} aria-hidden="true">
        ?
      </span>
      {t('help.title')}
    </Button>
  );
}

interface HelpStripProps {
  id: string;
  tool: Tool;
  open: boolean;
  onUnderstood: () => void;
}

/** Three answers in one line, between the title of a tool and the tool. */
export function HelpStrip({ id, tool, open, onUnderstood }: HelpStripProps) {
  return (
    <div id={id} hidden={!open} className={styles.strip}>
      {open && (
        <>
          <HelpWords tool={tool} className={styles.words} />
          <Button variant="secondary" onClick={onUnderstood}>
            {t('help.understood')}
          </Button>
        </>
      )}
    </div>
  );
}
