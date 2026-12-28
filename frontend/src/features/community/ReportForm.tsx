import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { t } from '@/i18n';
import { dataOf, type NewReport, type Reason, report } from '@/lib/api';

import styles from './community.module.css';

const REASONS = ['unsafe', 'harassment', 'spam', 'rights', 'other'] as const satisfies Reason[];

/** Ask an administrator to look at something. */
export function ReportForm({ target, name }: Pick<NewReport, 'target' | 'name'>) {
  return (
    <details className={styles.report}>
      <summary>{t('report.open')}</summary>
      <Form
        submitLabel={t('report.submit')}
        success={t('report.sent')}
        onSubmit={({ reason, note }) =>
          dataOf(report({ body: { target, name, reason: reason as Reason, note } }))
        }
      >
        <Field
          name="reason"
          label={t('report.reason')}
          choices={REASONS.map((reason) => [reason, t(`report.reason.${reason}`)])}
        />
        <Field name="note" label={t('report.note')} lines={2} maxLength={1000} />
      </Form>
    </details>
  );
}
