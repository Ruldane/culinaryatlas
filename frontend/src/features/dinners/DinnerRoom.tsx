import { type ReactNode, useEffect, useRef, useState } from 'react';
import { Link } from 'react-router';

import { type Bell, createBell } from '@/features/cooking/bell';
import { useWakeLock } from '@/features/cooking/useWakeLock';
import { formatDuration } from '@/features/recipes/quantity';
import { RecipePlate } from '@/features/recipes/RecipePlate';
import { formatMoment, t } from '@/i18n';
import type { Progress, Room, Seat } from '@/lib/api';

import { dueStep, momentOf, useSecondsLeft, writeCountdown } from './clock';
import styles from './DinnerRoom.module.css';

interface DinnerRoomProps {
  room: Room;
  /** When this answer came, on the clock of this device. */
  receivedAt: number;
  onProgress: (change: Progress) => void;
  children?: ReactNode;
}

/** One table for two kitchens: the same dish, the same steps, the same clock. */
export function DinnerRoom({ room, receivedAt, onProgress, children }: DinnerRoomProps) {
  const left = useSecondsLeft(room, receivedAt);
  const me = room.mine === 'host' ? room.host : room.guest;
  const other = room.mine === 'host' ? room.guest : room.host;
  const due = dueStep(left, room.steps, me.steps_done);
  const together = me.seated && other.seated;
  useWakeLock();
  return (
    <div className={styles.room} data-together={together}>
      <header>
        <p>{t('dinners.room.at', { moment: formatMoment(room.serve_at) })}</p>
        <h1>
          <Link to={`/recipes/${room.recipe.slug}`}>{room.recipe.title}</Link>
        </h1>
      </header>
      <section className={styles.table} aria-label={t('dinners.table')}>
        <Place seat={me} name={t('dinners.you')} steps={room.steps.length} room={room} />
        <div className={styles.clock}>
          <strong role="timer">{writeCountdown(left)}</strong>
          <span>{t(`dinners.moment.${together ? 'together' : momentOf(left, room)}`)}</span>
        </div>
        <Place
          seat={other}
          name={other.name ?? t('dinners.guest')}
          steps={room.steps.length}
          room={room}
        />
      </section>
      <p role="status" className={styles.say}>
        {together ? t('dinners.enjoy') : due !== null && t('dinners.due', { step: due + 1 })}
      </p>
      <div className={styles.buttons}>
        <button
          type="button"
          className={me.seated ? 'quiet' : undefined}
          aria-pressed={me.seated}
          onClick={() => {
            onProgress({ seated: !me.seated });
          }}
        >
          {t(me.seated ? 'dinners.standUp' : 'dinners.sitDown')}
        </button>
        <Sound due={due} />
      </div>
      <Steps room={room} me={me} other={other} left={left} onProgress={onProgress} />
      {children}
    </div>
  );
}

interface PlaceProps {
  seat: Seat;
  name: string;
  steps: number;
  room: Room;
}

function Place({ seat, name, steps, room }: PlaceProps) {
  const state = seat.seated ? 'seated' : seat.joined ? 'cooking' : 'away';
  return (
    <div className={styles.place} data-state={state}>
      <RecipePlate recipe={room.recipe} size="small" />
      <strong>{name}</strong>
      <progress max={steps} value={seat.steps_done} aria-label={t('dinners.progress', { name })} />
      <span>{t(`dinners.state.${state}`, { done: seat.steps_done, steps })}</span>
    </div>
  );
}

/** A browser only makes a sound after a touch, so the bell is a choice. */
function Sound({ due }: { due: number | null }) {
  const [on, setOn] = useState(false);
  const bell = useRef<Bell | null>(null);
  useEffect(
    () => () => {
      bell.current?.close();
    },
    [],
  );
  useEffect(() => {
    if (on && due !== null) bell.current?.ring();
  }, [on, due]);
  return (
    <button
      type="button"
      className="quiet"
      aria-pressed={on}
      onClick={() => {
        bell.current ??= createBell();
        bell.current.prepare();
        setOn(!on);
      }}
    >
      {t('dinners.bell')}
    </button>
  );
}

interface StepsProps {
  room: Room;
  me: Seat;
  other: Seat;
  left: number;
  onProgress: (change: Progress) => void;
}

function Steps({ room, me, other, left, onProgress }: StepsProps) {
  return (
    <ol className={styles.steps}>
      {room.steps.map((step, index) => {
        const done = index < me.steps_done;
        const wait = left - step.starts_before;
        const duration = formatDuration(step.seconds);
        return (
          <li key={step.step} data-done={done} data-now={index === me.steps_done}>
            <div>
              <small>
                {step.estimated ? t('timeline.estimated', { duration }) : duration}
                {!done && wait > 0 && `, ${t('dinners.in', { time: writeCountdown(wait) })}`}
              </small>
              <p>{step.instruction}</p>
              {index < other.steps_done && (
                <small className={styles.theirs}>
                  {t('dinners.theirs', { name: other.name ?? t('dinners.guest') })}
                </small>
              )}
            </div>
            <button
              type="button"
              className={done ? 'quiet' : undefined}
              aria-pressed={done}
              aria-label={t('dinners.done.label', { step: index + 1 })}
              onClick={() => {
                onProgress({ steps_done: done ? index : index + 1 });
              }}
            >
              {t('dinners.done')}
            </button>
          </li>
        );
      })}
    </ol>
  );
}
