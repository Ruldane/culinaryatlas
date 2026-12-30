import { useQuery } from '@tanstack/react-query';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { RequireUser } from '@/features/accounts/RequireUser';
import styles from '@/features/community/decisions.module.css';
import { COMMUNITY, useRefreshCommunity } from '@/features/community/useCommunity';
import { formatDate, t } from '@/i18n';
import { appeal, dataOf, listOwnDecisions, type OwnDecision } from '@/lib/api';

export function DecisionsPage() {
  return <RequireUser>{() => <Decisions />}</RequireUser>;
}

/** What administrators decided about the words of the person, who can answer once. */
function Decisions() {
  const { data, error } = useQuery({
    queryKey: [...COMMUNITY, 'decisions'],
    queryFn: async ({ signal }) => (await dataOf(listOwnDecisions({ signal }))).items,
  });
  return (
    <FormPage title={t('decisions.title')} text={t('decisions.text')}>
      {error && <p role="alert">{describeProblem(error)}</p>}
      {data?.length === 0 && <p>{t('decisions.empty')}</p>}
      <ul className={styles.decisions}>
        {data?.map((decision) => (
          <Decision key={decision.id} decision={decision} />
        ))}
      </ul>
    </FormPage>
  );
}

function Decision({ decision }: { decision: OwnDecision }) {
  const refresh = useRefreshCommunity();
  return (
    <li>
      <h2>
        {t(`moderation.target.${decision.target}`)}: {t(`moderation.done.${decision.action}`)}
      </h2>
      <blockquote>{decision.excerpt}</blockquote>
      <p>{decision.note}</p>
      <small>{formatDate(decision.created_at)}</small>
      {decision.appeal && (
        <p>
          <strong>{t('decisions.appealed')}</strong> {decision.appeal}
        </p>
      )}
      {decision.may_appeal && (
        <details>
          <summary>{t('decisions.appeal')}</summary>
          <Form
            submitLabel={t('decisions.appeal.submit')}
            onSubmit={async ({ body = '' }) => {
              await dataOf(appeal({ path: { action_id: decision.id }, body: { body } }));
              await refresh();
            }}
          >
            <Field
              name="body"
              label={t('decisions.appeal.body')}
              lines={4}
              maxLength={2000}
              required
            />
          </Form>
        </details>
      )}
    </li>
  );
}
