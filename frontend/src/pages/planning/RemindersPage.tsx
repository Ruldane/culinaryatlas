import { Link } from 'react-router';

import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { HowItWorks } from '@/features/help/HowItWorks';
import { EmptyPlate } from '@/features/pictures/EmptyPlate';
import { useReminders } from '@/features/reminders/useReminders';
import { language, t } from '@/i18n';
import type { Reminder } from '@/lib/api';
import { formatDay, formatWeekday, today } from '@/lib/days';

import styles from './reminders.module.css';

export function RemindersPage() {
  return <RequireUser>{() => <Loaded />}</RequireUser>;
}

function Loaded() {
  const { data: reminders, error } = useReminders();
  const day = today();
  const late = reminders?.filter((one) => one.late) ?? [];
  const ahead = reminders?.filter((one) => !one.late) ?? [];
  const days = [...new Set(ahead.map(({ due }) => due))];
  return (
    <FormPage
      title={t('reminders.title')}
      text={t('reminders.text')}
      help={<HowItWorks tool="reminders" />}
      aside={<Link to="/plan">{t('plan.title')}</Link>}
    >
      {error && <p role="alert">{describeProblem(error)}</p>}
      {!reminders && !error && <Waiting />}
      {reminders?.length === 0 && (
        <EmptyPlate foods={['lemon', 'bread', 'pepper']}>
          <p>{t('reminders.none')}</p>
        </EmptyPlate>
      )}
      {days.map((due) => (
        <Evening
          key={due}
          id={due}
          title={
            due === day
              ? t('reminders.tonight')
              : t('reminders.on', { weekday: formatWeekday(due), day: formatDay(due) })
          }
          reminders={ahead.filter((one) => one.due === due)}
        />
      ))}
      {late.length > 0 && (
        <Evening
          id="late"
          title={t('reminders.late')}
          text={t('reminders.late.text')}
          reminders={late}
        />
      )}
      {ahead.length > 0 && (
        <p>
          {/* A file for the calendar of the phone: the site itself wakes nobody up. */}
          <a
            className="button"
            href={`/api/v1/me/reminders/calendar?today=${day}&language=${language}`}
            download
          >
            {t('reminders.calendar')}
          </a>
        </p>
      )}
    </FormPage>
  );
}

interface EveningProps {
  id: string;
  title: string;
  text?: string;
  reminders: Reminder[];
}

function Evening({ id, title, text, reminders }: EveningProps) {
  return (
    <section aria-labelledby={`evening-${id}`} className={styles.evening}>
      <h2 id={`evening-${id}`}>{title}</h2>
      {text && <p>{text}</p>}
      <ul>
        {reminders.map((one) => (
          <li key={`${one.meal.id} ${one.kind} ${String(one.step)}`} data-kind={one.kind}>
            <Task reminder={one} />
          </li>
        ))}
      </ul>
    </section>
  );
}

function Task({ reminder }: { reminder: Reminder }) {
  const { kind, must, text, step, meal } = reminder;
  if (!meal.recipe) return null;
  const { slug, title } = meal.recipe;
  return (
    <>
      <h3>{t(`reminders.${kind}`)}</h3>
      {/* The words of the recipe, as they are. */}
      <p>{text}</p>
      <p>
        <small>
          {t('reminders.for')} <Link to={`/recipes/${slug}`}>{title}</Link>
          {', '}
          {t('reminders.meal', { weekday: formatWeekday(meal.day), day: formatDay(meal.day) })}
          {step !== null && ` ${t('reminders.step', { step })}`}
        </small>
      </p>
      {step !== null && step > 1 && kind !== 'soak' && (
        <p>
          <small>{t('reminders.before', { step })}</small>
        </p>
      )}
      {kind === 'thaw' && (
        <p>
          <small>{t('reminders.thaw.how')}</small>
        </p>
      )}
      {!must && (
        <p>
          <small>{t('reminders.better')}</small>
        </p>
      )}
    </>
  );
}
