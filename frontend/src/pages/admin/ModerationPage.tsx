import { useQuery, useQueryClient } from '@tanstack/react-query';
import { useId } from 'react';
import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { RequireUser } from '@/features/accounts/RequireUser';
import styles from '@/features/community/decisions.module.css';
import { formatDate, t } from '@/i18n';
import {
  type ActionItem,
  answerAppeal,
  type AppealItem,
  dataOf,
  type Decision,
  decideReport,
  openModerationDesk,
  type ReportItem,
  undoDecision,
} from '@/lib/api';

const ACTIONS = ['dismissed', 'hidden', 'suspended'] as const satisfies Decision['action'][];

export function ModerationPage() {
  return <RequireUser administrator>{() => <Desk />}</RequireUser>;
}

/** What waits for a decision, and the record of those that were taken. */
function Desk() {
  const { data: desk, error } = useQuery({
    queryKey: ['moderation'],
    queryFn: ({ signal }) => dataOf(openModerationDesk({ signal })),
  });
  return (
    <FormPage title={t('moderation.title')} text={t('moderation.text')}>
      {error && <p role="alert">{describeProblem(error)}</p>}
      {desk && (
        <div className={styles.desk}>
          <section aria-labelledby="waiting-title">
            <h2 id="waiting-title">{t('moderation.waiting')}</h2>
            {desk.reports.length === 0 && <p>{t('moderation.empty')}</p>}
            <ul className={styles.decisions}>
              {desk.reports.map((report) => (
                <Report key={report.id} report={report} />
              ))}
            </ul>
          </section>
          {desk.appeals.length > 0 && (
            <section aria-labelledby="appeals-title">
              <h2 id="appeals-title">{t('moderation.appeals')}</h2>
              <ul className={styles.decisions}>
                {desk.appeals.map((appeal) => (
                  <Appeal key={appeal.decision.id} appeal={appeal} />
                ))}
              </ul>
            </section>
          )}
          <section aria-labelledby="record-title">
            <h2 id="record-title">{t('moderation.record')}</h2>
            {desk.actions.length === 0 && <p>{t('moderation.record.empty')}</p>}
            <ul className={styles.decisions}>
              {desk.actions.map((line) => (
                <Line key={line.id} line={line} />
              ))}
            </ul>
          </section>
        </div>
      )}
    </FormPage>
  );
}

function useRefresh() {
  const queries = useQueryClient();
  return () => queries.invalidateQueries();
}

function Note() {
  return <Field name="note" label={t('moderation.note')} lines={2} maxLength={1000} required />;
}

function Report({ report }: { report: ReportItem }) {
  const refresh = useRefresh();
  const title = useId();
  const actions = ACTIONS.filter((action) =>
    action === 'hidden' ? report.target !== 'person' : action !== 'suspended' || report.person,
  );
  return (
    <li aria-labelledby={title}>
      <h3 id={title}>
        {t(`moderation.target.${report.target}`)}: {t(`report.reason.${report.reason}`)}
      </h3>
      <blockquote>{report.excerpt}</blockquote>
      {report.note && <p>{report.note}</p>}
      <small>
        {t('moderation.by', {
          author: report.person?.display_name ?? t('moderation.nobody'),
          reporter: report.reporter?.display_name ?? t('moderation.unknown'),
          date: formatDate(report.created_at),
        })}
      </small>
      {report.recipe_slug && (
        <Link to={`/recipes/${report.recipe_slug}`}>{t('moderation.where')}</Link>
      )}
      <details>
        <summary>{t('moderation.decide')}</summary>
        <Form
          submitLabel={t('moderation.submit')}
          onSubmit={async ({ action, note = '' }) => {
            const body = { action: action as Decision['action'], note };
            await dataOf(decideReport({ path: { report_id: report.id }, body }));
            await refresh();
          }}
        >
          <Field
            name="action"
            label={t('moderation.action')}
            choices={actions.map((action) => [action, t(`moderation.action.${action}`)])}
          />
          <Note />
        </Form>
      </details>
    </li>
  );
}

function Appeal({ appeal: { decision, body } }: { appeal: AppealItem }) {
  const refresh = useRefresh();
  return (
    <Line line={decision}>
      <p>
        <strong>{t('moderation.answer')}</strong> {body}
      </p>
      <details>
        <summary>{t('moderation.decide')}</summary>
        <Form
          submitLabel={t('moderation.submit')}
          onSubmit={async ({ accepted, note = '' }) => {
            const answer = { accepted: accepted === 'true', note };
            await dataOf(answerAppeal({ path: { action_id: decision.id }, body: answer }));
            await refresh();
          }}
        >
          <Field
            name="accepted"
            label={t('moderation.action')}
            choices={[
              ['false', t('moderation.answer.false')],
              ['true', t('moderation.answer.true')],
            ]}
          />
          <Note />
        </Form>
      </details>
    </Line>
  );
}

function Line({ line, children }: { line: ActionItem; children?: React.ReactNode }) {
  const refresh = useRefresh();
  return (
    <li>
      <h3>
        {t(`moderation.target.${line.target}`)}: {t(`moderation.done.${line.action}`)}
      </h3>
      <blockquote>{line.excerpt}</blockquote>
      <small>
        {t('moderation.line', {
          moderator: line.moderator?.display_name ?? t('moderation.unknown'),
          date: formatDate(line.created_at),
          note: line.note,
        })}
      </small>
      {children ??
        (line.in_force && (
          <details>
            <summary>{t('moderation.undo')}</summary>
            <Form
              submitLabel={t('moderation.undo.submit')}
              onSubmit={async ({ note = '' }) => {
                await dataOf(undoDecision({ path: { action_id: line.id }, body: { note } }));
                await refresh();
              }}
            >
              <Note />
            </Form>
          </details>
        ))}
    </li>
  );
}
