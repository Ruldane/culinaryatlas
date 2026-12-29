import { useId, useState } from 'react';
import { Link, useSearchParams } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { useBasket } from '@/features/basket/basket';
import { useTimeline } from '@/features/ideas/useIdeas';
import { formatDuration } from '@/features/recipes/quantity';
import { t } from '@/i18n';
import type { TimedStep, Timeline } from '@/lib/api';

import styles from './timeline.module.css';

const MOST_DISHES = 5;
const DAY = 24 * 60 * 60;

/** Several dishes, one plan. The address names the recipes; without any, the basket does. */
export function TimelinePage() {
  const [address] = useSearchParams();
  const basket = useBasket();
  const asked = address.getAll('slug');
  const slugs = (asked.length > 0 ? asked : basket.map(({ slug }) => slug)).slice(0, MOST_DISHES);
  const { data, error } = useTimeline(slugs);
  return (
    <div className={styles.page}>
      <PageTitle>{t('timeline.title')}</PageTitle>
      <header>
        <h1>{t('timeline.title')}</h1>
        <p>{t('timeline.text')}</p>
      </header>
      {slugs.length === 0 && (
        <p>
          {t('timeline.none')} <Link to="/basket">{t('timeline.toBasket')}</Link>
        </p>
      )}
      {error && <p role="alert">{describeProblem(error)}</p>}
      {slugs.length > 0 && !data && !error && <Waiting />}
      {data && <Plan timeline={data} />}
    </div>
  );
}

function readClock(text: string): number {
  const [hours = 0, minutes = 0] = text.split(':').map(Number);
  return (hours * 60 + minutes) * 60;
}

/** Write a moment as people read it on a clock, even when it falls on the day before. */
function writeClock(seconds: number): string {
  const minutes = Math.floor((((seconds % DAY) + DAY) % DAY) / 60);
  return [Math.floor(minutes / 60), minutes % 60]
    .map((part) => String(part).padStart(2, '0'))
    .join(':');
}

function Plan({ timeline }: { timeline: Timeline }) {
  const id = useId();
  const [serve, setServe] = useState('19:30');
  const dinner = readClock(serve || '19:30');
  const steps = [...timeline.steps].sort((a, b) => b.starts_before - a.starts_before);
  return (
    <>
      <ul className={styles.dishes}>
        {timeline.recipes.map(({ slug, title }, dish) => (
          <li key={slug} data-dish={dish}>
            <Link to={`/recipes/${slug}`}>{title}</Link>
          </li>
        ))}
      </ul>
      <p className={styles.serve}>
        <label htmlFor={id}>{t('timeline.serve')}</label>
        <input
          id={id}
          type="time"
          value={serve}
          onChange={({ target }) => {
            setServe(target.value);
          }}
        />
        <output htmlFor={id}>
          {t('timeline.start', {
            time: writeClock(dinner - timeline.seconds),
            duration: formatDuration(Math.ceil(timeline.seconds / 60) * 60),
          })}
        </output>
      </p>
      <ol className={styles.steps}>
        {steps.map((step) => (
          <Moment
            key={`${String(step.dish)} ${String(step.step)}`}
            step={step}
            time={writeClock(dinner - step.starts_before)}
            title={timeline.recipes[step.dish]?.title ?? ''}
          />
        ))}
        <li className={styles.end}>
          <time>{writeClock(dinner)}</time>
          <p>{t('timeline.now')}</p>
        </li>
      </ol>
      <p>{t('timeline.note')}</p>
    </>
  );
}

function Moment({ step, time, title }: { step: TimedStep; time: string; title: string }) {
  const duration = formatDuration(step.seconds);
  return (
    <li data-dish={step.dish} data-hands={step.hands} data-reveal="">
      <time>{time}</time>
      <div>
        <small>
          {title}, {t(step.hands ? 'timeline.hands' : 'timeline.alone')},{' '}
          {step.estimated ? t('timeline.estimated', { duration }) : duration}
        </small>
        <p>{step.instruction}</p>
      </div>
    </li>
  );
}
