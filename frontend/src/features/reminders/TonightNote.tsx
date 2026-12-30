import { Link } from 'react-router';

import { t } from '@/i18n';
import { today } from '@/i18n/days';

import { useReminders } from './useReminders';

/** One line for the page of the week, when something waits for tonight. */
export function TonightNote() {
  const waiting = useReminders().data?.filter(({ due }) => due <= today()) ?? [];
  if (waiting.length === 0) return null;
  return (
    <p>
      <Link to="/reminders">{t('reminders.tonight.count', { count: waiting.length })}</Link>
    </p>
  );
}
