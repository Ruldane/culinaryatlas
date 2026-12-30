import { useEffect, useEffectEvent, useRef, useState } from 'react';
import { Link, useParams, useSearchParams } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { Button, ButtonLink } from '@/components/ui/Button';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { GestureText } from '@/features/gestures/GestureText';
import { StepTimer } from '@/features/cooking/StepTimer';
import { TimerBar } from '@/features/cooking/TimerBar';
import { useTimers } from '@/features/cooking/useTimers';
import { useWakeLock } from '@/features/cooking/useWakeLock';
import { Rescue } from '@/features/kitchenHelp/Rescue';
import { ActionPicture } from '@/features/pictures/ActionPicture';
import { actionOf } from '@/features/pictures/actions';
import { useReading } from '@/features/reading/useReading';
import { IngredientList } from '@/features/recipes/IngredientList';
import { useScale } from '@/features/recipes/scaling';
import { useRecipe } from '@/features/recipes/useRecipe';
import { RecipePlate } from '@/features/recipes/RecipePlate';
import { VoiceControls } from '@/features/voice/VoiceControls';
import { language, t } from '@/i18n';
import type { RecipeDetail } from '@/lib/api';

import styles from './CookingPage.module.css';

/** One step at a time, in letters that can be read from across the kitchen. */
export function CookingPage() {
  const { slug = '' } = useParams();
  const { data: recipe, error } = useRecipe(slug);
  const main = useRef<HTMLElement>(null);
  // Without a page load, a screen reader would not notice that the page has changed.
  useEffect(() => {
    main.current?.focus();
  }, []);
  let content = <Waiting />;
  if (error) {
    content = (
      <Notice title={t('error.title')} text={describeProblem(error)}>
        <Link to={`/recipes/${slug}`}>{t('cook.leave')}</Link>
      </Notice>
    );
  } else if (recipe) {
    content = <Cooking recipe={recipe} />;
  }
  return (
    <main ref={main} tabIndex={-1} className={styles.page}>
      {content}
    </main>
  );
}

function Cooking({ recipe: original }: { recipe: RecipeDetail }) {
  const { recipe, textLanguage } = useReading(original);
  const count = recipe.steps.length;
  const { step, move, open } = useStep(count);
  const { factor, search } = useScale(recipe.servings);
  const timers = useTimers(recipe.slug);
  const awake = useWakeLock();
  const current = recipe.steps[step - 1];
  return (
    <>
      <PageTitle>{recipe.title}</PageTitle>
      <header className={styles.header}>
        <Link to={{ pathname: `/recipes/${recipe.slug}`, search }}>{t('cook.leave')}</Link>
        <h1 lang={textLanguage}>{recipe.title}</h1>
      </header>
      <TimerBar {...timers} current={step} onOpen={open} />
      <details className={styles.ingredients}>
        <summary>{t('cook.ingredients')}</summary>
        <IngredientList lang={textLanguage} items={recipe.ingredients} factor={factor} />
      </details>
      <section className={styles.stage}>
        <div aria-live="polite" className={styles.step}>
          {current ? (
            <>
              <h2>
                <span aria-hidden="true">{step}</span>
                <span className="visually-hidden">{t('cook.step', { step, count })}</span>
              </h2>
              <p lang={textLanguage}>
                <GestureText key={step} text={current.instruction} lang={textLanguage} />
              </p>
              <ActionPicture
                key={step}
                action={actionOf(current.instruction)}
                className={styles.scene}
              />
            </>
          ) : (
            <>
              <h2 className={styles.done}>{t('cook.done.title')}</h2>
              <p>{t('cook.done.text')}</p>
            </>
          )}
        </div>
        {!current && <RecipePlate recipe={recipe} size="medium" className={styles.plate} />}
        {current?.duration_seconds && (
          <StepTimer {...timers} step={step} seconds={current.duration_seconds} />
        )}
      </section>
      <nav className={styles.controls} aria-label={t('recipe.method')}>
        <progress value={Math.min(step, count)} max={count} aria-hidden="true" />
        <Button
          variant="secondary"
          aria-disabled={step === 1}
          onClick={() => {
            move(-1);
          }}
        >
          {t('cook.previous')}
        </Button>
        <p>{current ? t('cook.step', { step, count }) : ''}</p>
        {current ? (
          <Button
            onClick={() => {
              move(1);
            }}
          >
            {step === count ? t('cook.finish') : t('cook.next')}
          </Button>
        ) : (
          <ButtonLink to={{ pathname: `/recipes/${recipe.slug}`, search }}>
            {t('cook.leave')}
          </ButtonLink>
        )}
      </nav>
      <VoiceControls
        text={current?.instruction ?? t('cook.done.text')}
        lang={current ? textLanguage : language}
        onMove={move}
      />
      {current && <Rescue slug={recipe.slug} step={step} />}
      <p className={styles.help}>
        {t('cook.keys')} {awake && t('cook.awake')}
      </p>
    </>
  );
}

/**
 * The step on screen. The address follows it, so a page that reloads opens at the same place.
 * It only follows: waiting for the address would lose quick presses.
 */
function useStep(count: number) {
  const [address, setAddress] = useSearchParams();
  // One more than the last step is the end of the recipe.
  const clamp = (wanted: number) => Math.min(Math.max(wanted, 1), count + 1);
  const [step, setStep] = useState(() => {
    const wanted = Number(address.get('step') ?? 1);
    return Number.isInteger(wanted) ? clamp(wanted) : 1;
  });

  function move(by: 1 | -1) {
    setStep((current) => clamp(current + by));
  }

  const followStep = useEffectEvent(() => {
    if (Number(address.get('step') ?? 1) === step) return;
    const next = new URLSearchParams(address);
    next.set('step', String(step));
    // Going back must leave the cooking mode, not replay each step.
    setAddress(next, { replace: true });
  });
  useEffect(() => {
    followStep();
  }, [step]);

  const onKey = useEffectEvent((event: KeyboardEvent) => {
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    if (event.key === 'ArrowRight') move(1);
    if (event.key === 'ArrowLeft') move(-1);
  });
  useEffect(() => {
    const listener = (event: KeyboardEvent) => {
      onKey(event);
    };
    window.addEventListener('keydown', listener);
    return () => {
      window.removeEventListener('keydown', listener);
    };
  }, []);

  return { step, move, open: setStep };
}
