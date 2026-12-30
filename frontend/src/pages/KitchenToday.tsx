import type { ReactNode } from 'react';
import { Link } from 'react-router';

import { useBasket } from '@/features/basket/basket';
import { useMealPlan, usePantry } from '@/features/planning/usePlanning';
import { joinNames, t } from '@/i18n';
import { addDays, formatDay, formatWeekday, today } from '@/i18n/days';
import type { Meal, PantryEntry } from '@/lib/api';

import styles from './KitchenToday.module.css';

const DAYS_AHEAD = 6;
/** A food counts as urgent this many days before its date. */
const SOON = 3;
const MOST_NAMES = 3;
/** The hour when each meal is over. */
const OVER = { breakfast: 11, lunch: 15, snack: 18, dinner: 24 } as const;

/** The three things that a person comes to check: the next meal, the pantry and the basket. */
export function KitchenToday() {
  const day = today();
  const meals = useMealPlan(day, addDays(day, DAYS_AHEAD)).data;
  const pantry = usePantry().data;
  const basket = useBasket();
  return (
    <section aria-label={t('kitchen.today')} className={styles.today}>
      {meals && <NextMeal meal={meals.find((meal) => isAhead(meal, day))} />}
      {pantry && <UseSoon foods={pantry.items.filter((food) => isUrgent(food, day))} />}
      <Fact title={t('kitchen.today.basket')} link={['/basket', t('kitchen.today.basket.see')]}>
        {basket.length > 0
          ? joinNames(basket.slice(0, MOST_NAMES).map(({ title }) => title))
          : t('kitchen.today.basket.none')}
      </Fact>
    </section>
  );
}

function isAhead({ day, slot }: Meal, now: string): boolean {
  return day > now || new Date().getHours() < OVER[slot];
}

function isUrgent({ expires_on, frozen }: PantryEntry, day: string): boolean {
  return !frozen && expires_on !== null && expires_on >= day && expires_on <= addDays(day, SOON);
}

function NextMeal({ meal }: { meal: Meal | undefined }) {
  if (!meal?.recipe) {
    return (
      <Fact title={t('kitchen.today.meal')} link={['/plan', t('kitchen.today.meal.plan')]}>
        {t('kitchen.today.meal.none')}
      </Fact>
    );
  }
  const { recipe, day, slot } = meal;
  return (
    <Fact title={t('kitchen.today.meal')} link={[`/recipes/${recipe.slug}`, recipe.title]}>
      {t('kitchen.today.meal.at', { day: formatWeekday(day), slot: t(`plan.slot.${slot}`) })}
    </Fact>
  );
}

function UseSoon({ foods }: { foods: readonly PantryEntry[] }) {
  const first = foods.map(({ expires_on }) => expires_on ?? '').sort()[0];
  if (!first) {
    return (
      <Fact title={t('kitchen.today.food')} link={['/pantry', t('kitchen.today.food.see')]}>
        {t('kitchen.today.food.none')}
      </Fact>
    );
  }
  const names = joinNames(foods.slice(0, MOST_NAMES).map(({ name }) => name));
  return (
    <Fact title={t('kitchen.today.food')} link={['/waste', t('kitchen.today.food.cook')]}>
      {t('kitchen.today.food.by', { names, day: formatDay(first) })}
    </Fact>
  );
}

interface FactProps {
  title: string;
  link: readonly [to: string, label: string];
  children: ReactNode;
}

function Fact({ title, link: [to, label], children }: FactProps) {
  return (
    <div className={styles.fact}>
      <h2>{title}</h2>
      <p>{children}</p>
      <Link to={to}>{label}</Link>
    </div>
  );
}
