import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { useCurrentUser } from '@/features/accounts/useSession';
import { t } from '@/i18n';
import { askRescue, dataOf, type RescueAnswer } from '@/lib/api';

import { HelpProblem } from './HelpProblem';
import styles from './kitchenHelp.module.css';
import { SafetyNotes } from './SafetyNotes';
import { useKitchenHelp } from './useKitchenHelp';

/** Help for a dish that goes wrong, at the step on screen. */
export function Rescue({ slug, step }: { slug: string; step: number }) {
  const user = useCurrentUser();
  const { ask, help, working } = useKitchenHelp((said: string) =>
    dataOf(askRescue({ body: { slug, step, problem: said } })),
  );
  if (user === undefined) return null;
  return (
    <details className={styles.rescue}>
      <summary>{t('rescue.title')}</summary>
      {user ? (
        <>
          <p>{t('rescue.text')}</p>
          <Form
            submitLabel={t('rescue.submit')}
            onSubmit={({ problem: said = '' }) => (working ? Promise.resolve() : ask(said))}
          >
            <Field
              name="problem"
              label={t('rescue.problem')}
              lines={2}
              minLength={3}
              maxLength={500}
              required
            />
          </Form>
          <p role="status">{working && t('rescue.working')}</p>
          <HelpProblem title={t('rescue.failed')} help={help} />
          {help?.rescue && <Advice answer={help.rescue} />}
        </>
      ) : (
        <p>
          <Link to="/sign-in" state={{ from: `/recipes/${slug}/cook?step=${String(step)}` }}>
            {t('rescue.signIn')}
          </Link>
        </p>
      )}
    </details>
  );
}

function Advice({ answer }: { answer: RescueAnswer }) {
  const { throw_away, message, now, next_time, notes } = answer;
  return (
    <div className={styles.advice} data-throw={throw_away} aria-live="polite">
      {throw_away && <strong>{t('rescue.throw')}</strong>}
      <p>{message || (throw_away && t('rescue.throw.why'))}</p>
      {now.length > 0 && (
        <>
          <h3>{t('rescue.now')}</h3>
          <ol>
            {now.map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ol>
        </>
      )}
      {next_time && (
        <p>
          <strong>{t('rescue.next')}</strong> {next_time}
        </p>
      )}
      <SafetyNotes notes={notes} />
    </div>
  );
}
