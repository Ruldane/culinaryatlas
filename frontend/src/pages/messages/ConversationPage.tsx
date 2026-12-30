import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router';

import { PageHeader } from '@/components/ui/PageHeader';
import { Page } from '@/components/ui/Page';
import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { Notice } from '@/components/ui/Notice';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { ReportForm } from '@/features/community/ReportForm';
import { useConversation, useMarkRead, useSendMessage } from '@/features/messages/useMessages';
import { formatMoment, t } from '@/i18n';
import type { MessageItem } from '@/lib/api';

import styles from './messages.module.css';

export function ConversationPage() {
  const { handle = '' } = useParams();
  return <RequireUser>{() => <Conversation key={handle} handle={handle} />}</RequireUser>;
}

/** Two people, the latest message at the bottom, beside the place to write. */
function Conversation({ handle }: { handle: string }) {
  const conversation = useConversation(handle);
  const markRead = useMarkRead(handle);
  const send = useSendMessage(handle);
  // A new form for the next message.
  const [sent, setSent] = useState(0);
  const pages = conversation.data?.pages;
  const latest = pages?.[0]?.messages[0]?.id;

  useEffect(() => {
    if (latest) markRead();
  }, [latest, markRead]);

  if (conversation.error && !pages) {
    return <Notice title={t('error.title')} text={describeProblem(conversation.error)} />;
  }
  const [first] = pages ?? [];
  if (!first) return <Waiting />;
  const messages = pages?.flatMap((page) => page.messages).reverse() ?? [];
  const { person } = first;
  const title = t('messages.with', { name: person.display_name });
  return (
    <Page title={title} className={styles.conversation}>
      <PageHeader
        title={<Link to={`/cooks/${person.handle}`}>{person.display_name}</Link>}
        actions={<Link to="/messages">{t('messages.back')}</Link>}
      />
      {conversation.hasNextPage && (
        <Button variant="secondary" onClick={() => void conversation.fetchNextPage()}>
          {t('messages.older')}
        </Button>
      )}
      {messages.length === 0 && <p>{t('messages.none')}</p>}
      <ol className={styles.messages} aria-label={title} aria-live="polite">
        {messages.map((message) => (
          <Message key={message.id} message={message} name={person.display_name} />
        ))}
      </ol>
      {first.may_write ? (
        <Form
          key={sent}
          submitLabel={t('messages.submit')}
          onSubmit={async ({ body = '' }) => {
            await send(body);
            setSent(sent + 1);
          }}
        >
          <Field name="body" label={t('messages.body')} lines={3} maxLength={2000} required />
        </Form>
      ) : (
        <p>{t('messages.closed')}</p>
      )}
    </Page>
  );
}

function Message({ message, name }: { message: MessageItem; name: string }) {
  const { mine, body, created_at } = message;
  return (
    <li data-mine={mine}>
      <small>
        {mine ? t('messages.me') : name}, {formatMoment(created_at)}
      </small>
      <p>{body ?? <em>{t('messages.removed')}</em>}</p>
      {!mine && body !== null && <ReportForm target="message" name={message.id} />}
    </li>
  );
}
