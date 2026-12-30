import { useMutation, useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router';

import { Choices } from '@/components/forms/Choices';
import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { COMMUNITY, useRefreshCommunity } from '@/features/community/useCommunity';
import { t } from '@/i18n';
import {
  changeCommunityChoices,
  type CommunityChoices,
  dataOf,
  getCommunityChoices,
  listBlocks,
  type MessagesFrom,
  unblock,
} from '@/lib/api';

import styles from './community.module.css';

const KINDS = ['follow', 'comment', 'message', 'reminder'] as const;
const WRITERS = ['nobody', 'followers'] as const satisfies MessagesFrom[];

export function CommunityPage() {
  return <RequireUser>{() => <Community />}</RequireUser>;
}

function Community() {
  const { data, error } = useQuery({
    queryKey: [...COMMUNITY, 'choices'],
    queryFn: ({ signal }) => dataOf(getCommunityChoices({ signal })),
  });
  return (
    <FormPage title={t('community.title')} text={t('community.text')}>
      {error && <p role="alert">{describeProblem(error)}</p>}
      {data ? <ChoicesForm choices={data} /> : !error && <Waiting />}
      <Blocks />
    </FormPage>
  );
}

function ChoicesForm({ choices }: { choices: CommunityChoices }) {
  const refresh = useRefreshCommunity();
  const [muted, setMuted] = useState<CommunityChoices['muted']>(choices.muted);
  return (
    <Form
      submitLabel={t('community.submit')}
      success={t('community.saved')}
      onSubmit={async ({ messages_from }) => {
        const body = { messages_from: messages_from as MessagesFrom, muted };
        await dataOf(changeCommunityChoices({ body }));
        await refresh();
      }}
    >
      <Field
        name="messages_from"
        label={t('community.messages')}
        defaultValue={choices.messages_from}
        choices={WRITERS.map((value) => [value, t(`community.messages.${value}`)])}
      />
      <Choices
        title={t('community.muted')}
        hint={t('community.muted.hint')}
        options={KINDS.map((kind) => [kind, t(`community.muted.${kind}`)])}
        chosen={muted}
        onChange={(chosen) => {
          setMuted([...chosen]);
        }}
      />
    </Form>
  );
}

function Blocks() {
  const refresh = useRefreshCommunity();
  const { data: people } = useQuery({
    queryKey: [...COMMUNITY, 'blocks'],
    queryFn: async ({ signal }) => (await dataOf(listBlocks({ signal }))).items,
  });
  const allow = useMutation({
    mutationFn: (handle: string) => dataOf(unblock({ path: { handle } })),
    onSuccess: refresh,
  });
  if (!people) return null;
  return (
    <section className={styles.apart} aria-labelledby="blocks-title">
      <h2 id="blocks-title">{t('community.blocks')}</h2>
      {people.length === 0 && <p>{t('community.blocks.empty')}</p>}
      {allow.error && <p role="alert">{describeProblem(allow.error)}</p>}
      <ul className={styles.names}>
        {people.map(({ handle, display_name }) => (
          <li key={handle}>
            <Link to={`/cooks/${handle}`}>{display_name}</Link>
            <Button
              variant="secondary"
              aria-label={`${t('cook.unblock')} ${display_name}`}
              onClick={() => {
                allow.mutate(handle);
              }}
            >
              {t('cook.unblock')}
            </Button>
          </li>
        ))}
      </ul>
    </section>
  );
}
