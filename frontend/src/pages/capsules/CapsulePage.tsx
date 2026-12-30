import { describeProblem } from '@/components/forms/problems';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { useLinkToken } from '@/features/accounts/useLinkToken';
import { Inside } from '@/features/capsules/Inside';
import { Jar } from '@/features/capsules/Jar';
import { useHeldCapsule } from '@/features/capsules/useCapsules';
import { t } from '@/i18n';
import { daysBetween, formatLongDay, today } from '@/i18n/days';

import styles from './capsules.module.css';

/** Where a capsule waits for someone. */
export function CapsulePage() {
  const secret = useLinkToken('token');
  if (!secret) return <Notice title={t('capsule.missing')} text={t('link.missing.text')} />;
  return <Held secret={secret} />;
}

function Held({ secret }: { secret: string }) {
  const { capsule: page, hear } = useHeldCapsule(secret);
  if (page.error) {
    return <Notice title={t('capsule.missing')} text={describeProblem(page.error)} />;
  }
  if (!page.data) return <Waiting />;
  const { to, sender, open, opens_on, has_voice } = page.data;
  return (
    <div className={styles.page}>
      <PageTitle>{t('capsule.hello', { name: to })}</PageTitle>
      <div className={styles.sealing}>
        <div className={styles.jar}>
          <Jar open={open} name={to} />
        </div>
        <div className={styles.form}>
          <h1>{t('capsule.hello', { name: to })}</h1>
          {open ? (
            <>
              <p>{t('capsule.from.open', { name: sender })}</p>
              <Inside capsule={page.data} hear={hear} heading="h2" />
            </>
          ) : (
            <>
              <p>{t('capsule.from', { name: sender, day: formatLongDay(opens_on) })}</p>
              <p className={styles.days}>
                {t('capsule.wait', {
                  days: String(Math.max(1, daysBetween(today(), opens_on))),
                })}
              </p>
              {has_voice && <p>{t('capsule.voice.inside')}</p>}
              <p>{t('capsule.keep')}</p>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
