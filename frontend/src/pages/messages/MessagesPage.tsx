import { Link } from 'react-router';

import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { RequireUser } from '@/features/accounts/RequireUser';
import { useConversations } from '@/features/messages/useMessages';
import { EmptyPlate } from '@/features/pictures/EmptyPlate';
import { HowItWorks } from '@/features/help/HowItWorks';
import { formatMoment, t } from '@/i18n';

import styles from './messages.module.css';

export function MessagesPage() {
  return <RequireUser>{() => <Conversations />}</RequireUser>;
}

/** Everyone that the person writes with, the latest first. */
function Conversations() {
  const { data, error } = useConversations();
  return (
    <FormPage
      title={t('messages.title')}
      text={t('messages.text')}
      help={<HowItWorks tool="messages" />}
      aside={<Link to="/account/community">{t('account.community')}</Link>}
    >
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
    </FormPage>
  );
}
