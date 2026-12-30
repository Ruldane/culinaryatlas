import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { useCurrentUser } from '@/features/accounts/useSession';
import { t } from '@/i18n';

import styles from './community.module.css';
import { useReactions } from './useCommunity';

const KINDS = ['cooked', 'loved'] as const;

/** One word about a recipe, counted for everyone. */
export function Reactions({ slug }: { slug: string }) {
  const user = useCurrentUser();
  const { reactions, change } = useReactions(slug);
  if (!reactions) return null;
  return (
    <div className={styles.reactions} role="group" aria-label={t('reactions.label')}>
      {KINDS.map((kind) => {
        const text = t('reactions.count', { name: t(`reactions.${kind}`), count: reactions[kind] });
        const on = reactions.mine.includes(kind);
        if (!user) return <span key={kind}>{text}</span>;
        return (
          <Button
            key={kind}

            variant="secondary"
            aria-pressed={on}
            onClick={() => {
              if (!change.isPending) change.mutate({ kind, on: !on });
            }}
          >
            {text}
          </Button>
        );
      })}
      {change.error && <p role="alert">{describeProblem(change.error)}</p>}
    </div>
  );
}
