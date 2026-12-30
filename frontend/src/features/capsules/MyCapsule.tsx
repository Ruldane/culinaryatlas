import { describeProblem } from '@/components/forms/problems';
import { LinkToSend } from '@/components/links/LinkToSend';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { t } from '@/i18n';
import type { CapsuleItem } from '@/lib/api';
import { formatLongDay } from '@/i18n/days';

import { Inside } from './Inside';
import { Jar } from './Jar';
import styles from './MyCapsule.module.css';
import { useCapsule } from './useCapsules';

/** One capsule on the shelf of its author. */
export function MyCapsule({ capsule }: { capsule: CapsuleItem }) {
  const { remove, renew, hear } = useCapsule(capsule.id);
  const problem = remove.error ?? renew.error;
  const { to, open, opens_on } = capsule;
  return (
    <article className={styles.capsule} aria-label={t('capsule.for', { name: to })}>
      <Jar open={open} name={to} />
      <div>
        <h3>{t('capsule.for', { name: to })}</h3>
        <p>
          {t(open ? 'capsule.opened.on' : 'capsule.opens.on', { day: formatLongDay(opens_on) })}
        </p>
        {open && <Inside capsule={capsule} hear={hear} heading="h4" />}
        {renew.data && (
          <LinkToSend
            text={t('capsule.link', { name: to })}
            page="/capsule"
            secret={renew.data.secret}
            subject={t('capsule.mail')}
          />
        )}
        {problem && <p role="alert">{describeProblem(problem)}</p>}
        <div className={styles.tools}>
          <ConfirmButton
            label={t('capsule.renew')}
            question={t('capsule.renew.question')}
            confirmLabel={t('capsule.renew')}
            onConfirm={renew.mutate}
          />
          <ConfirmButton
            label={t('capsule.delete')}
            question={t('capsule.delete.question')}
            confirmLabel={t('capsule.delete')}
            onConfirm={remove.mutate}
          />
        </div>
      </div>
    </article>
  );
}
