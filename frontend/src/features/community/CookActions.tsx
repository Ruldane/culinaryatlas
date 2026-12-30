import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { t } from '@/i18n';
import type { Cook } from '@/lib/api';

import styles from './community.module.css';
import { ReportForm } from './ReportForm';
import { useChangeRelation, useRelation } from './useCommunity';

/** What a signed-in person can do on the page of someone else. */
export function CookActions({ cook }: { cook: Cook }) {
  const relation = useRelation(cook.handle);
  const change = useChangeRelation(cook.handle);
  if (!relation || relation.myself) return null;
  const { following, blocked } = relation;
  return (
    <div className={styles.actions}>
      {blocked ? (
        <>
          <p>{t('cook.blocked')}</p>
          <Button
            variant="secondary"
            onClick={() => {
              change.mutate('unblock');
            }}
          >
            {t('cook.unblock')}
          </Button>
        </>
      ) : (
        <>
          <Button
            variant={following ? 'secondary' : 'primary'}
            aria-pressed={following}
            onClick={() => {
              if (!change.isPending) change.mutate(following ? 'unfollow' : 'follow');
            }}
          >
            {t(following ? 'cook.following' : 'cook.follow')}
          </Button>
          {relation.may_write && <Link to={`/messages/${cook.handle}`}>{t('cook.write')}</Link>}
          <ConfirmButton
            label={t('cook.block')}
            question={t('cook.block.question', { name: cook.display_name })}
            confirmLabel={t('cook.block.confirm')}
            onConfirm={() => {
              change.mutate('block');
            }}
          />
        </>
      )}
      <ReportForm target="person" name={cook.handle} />
      {change.error && <p role="alert">{describeProblem(change.error)}</p>}
    </div>
  );
}
