import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Panel } from '@/components/ui/Panel';
import { RequireUser } from '@/features/accounts/RequireUser';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { useConversations } from '@/features/messages/useMessages';
import { EmptyPlate } from '@/features/pictures/EmptyPlate';
import { formatMoment, t } from '@/i18n';

import styles from './messages.module.css';

export function MessagesPage() {
  return <RequireUser>{() => <Conversations />}</RequireUser>;
}

/** Everyone that the person writes with, the latest first. */
function Conversations() {
  const { data, error } = useConversations();
  return (
    <ToolPage
      tool="messages"
      title={t('messages.title')}
      text={t('messages.text')}
      aside={<Link to="/account/community">{t('account.community')}</Link>}
    >
      <Panel>
        {error && <p role="alert">{describeProblem(error)}</p>}
        {data?.length === 0 && (
          <EmptyPlate foods={['egg', 'bread', 'cheese']}>
            <p>{t('messages.empty')}</p>
          </EmptyPlate>
        )}
        <ul className={styles.people}>
          {data?.map(({ person, updated_at, unread }) => (
            <li key={person.handle}>
              <Link to={`/messages/${person.handle}`}>{person.display_name}</Link>
              {unread > 0 && <strong>{t('messages.unread', { count: unread })}</strong>}
              <small>{formatMoment(updated_at)}</small>
            </li>
          ))}
        </ul>
      </Panel>
    </ToolPage>
  );
}
