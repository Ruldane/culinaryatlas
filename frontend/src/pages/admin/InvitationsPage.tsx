import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';

import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { RequireUser } from '@/features/accounts/RequireUser';
import { formatDate, t } from '@/i18n';
import { createInvitation, dataOf, type InvitationSummary, listInvitations } from '@/lib/api';

import styles from './InvitationsPage.module.css';

export function InvitationsPage() {
  return <RequireUser administrator>{() => <Invitations />}</RequireUser>;
}

function describeState({ used_by, expires_at }: InvitationSummary): string {
  if (used_by) return t('invitations.used', { handle: used_by });
  if (new Date(expires_at) < new Date()) return t('invitations.expired');
  return t('invitations.waiting', { date: formatDate(expires_at) });
}

function Invitations() {
  const queries = useQueryClient();
  const list = useQuery({
    queryKey: ['invitations'],
    queryFn: ({ signal }) => dataOf(listInvitations({ signal })),
  });
  const create = useMutation({
    mutationFn: () => dataOf(createInvitation()),
    onSuccess: () => queries.invalidateQueries({ queryKey: ['invitations'] }),
  });
  const problem = create.error ?? list.error;
  const items = list.data?.items;
  return (
    <FormPage
      title={t('invitations.title')}
      text={t('invitations.text')}
      aside={
        <button
          type="button"
          onClick={() => {
            create.mutate();
          }}
        >
          {t('invitations.create')}
        </button>
      }
    >
      {problem && <p role="alert">{describeProblem(problem)}</p>}
      {create.data && <NewLink key={create.data.link} link={create.data.link} />}
      {items?.length === 0 && <p>{t('invitations.empty')}</p>}
      {items && items.length > 0 && (
        <table className={styles.table}>
          <thead>
            <tr>
              <th scope="col">{t('invitations.created')}</th>
              <th scope="col">{t('invitations.state')}</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item) => (
              <tr key={item.id}>
                <td>{formatDate(item.created_at)}</td>
                <td>{describeState(item)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </FormPage>
  );
}

function NewLink({ link }: { link: string }) {
  const [copied, setCopied] = useState(false);
  return (
    <div className={styles.link} role="status">
      <p>{t('invitations.link')}</p>
      <code>{link}</code>
      <button
        type="button"
        className="quiet"
        onClick={() => {
          void navigator.clipboard.writeText(link).then(() => {
            setCopied(true);
          });
        }}
      >
        {t(copied ? 'invitations.copied' : 'invitations.copy')}
      </button>
    </div>
  );
}
