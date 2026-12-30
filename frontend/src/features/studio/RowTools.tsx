import { Button } from '@/components/ui/Button';
import { t } from '@/i18n';

import styles from './rows.module.css';

interface RowToolsProps {
  /** Name of the line for a screen reader, such as "Ingredient 2". */
  name: string;
  index: number;
  count: number;
  onMove: (from: number, to: number) => void;
  onRemove: (index: number) => void;
}

/** Move a line up or down, or take it out. */
export function RowTools({ name, index, count, onMove, onRemove }: RowToolsProps) {
  const move = (step: number) => () => {
    const target = index + step;
    if (target >= 0 && target < count) onMove(index, target);
  };
  return (
    <div className={styles.tools}>
      <Button
        variant="secondary"
        aria-label={t('row.up', { name })}
        aria-disabled={index === 0}
        onClick={move(-1)}
      >
        ↑
      </Button>
      <Button
        variant="secondary"
        aria-label={t('row.down', { name })}
        aria-disabled={index === count - 1}
        onClick={move(1)}
      >
        ↓
      </Button>
      <Button
        variant="secondary"
        aria-label={t('row.remove', { name })}
        onClick={() => {
          onRemove(index);
        }}
      >
        ×
      </Button>
    </div>
  );
}
