import { useMutation } from '@tanstack/react-query';
import { useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { BatchNote } from '@/features/planning/BatchNote';
import { SLOT_CHOICES } from '@/features/planning/slots';
import { useMealPlan, useRefreshPlanning } from '@/features/planning/usePlanning';
import { HowItWorks } from '@/features/help/HowItWorks';
import { TonightNote } from '@/features/reminders/TonightNote';
import { t } from '@/i18n';
import { changeMeal, dataOf, type Meal, removeMeal, shopForPlan } from '@/lib/api';
import { addDays, formatDay, formatWeekday, isDay, today, weekOf } from '@/lib/days';

import styles from './planning.module.css';

export function PlanPage() {
  return <RequireUser>{() => <Plan />}</RequireUser>;
}

/** Seven days, from Monday. The address holds the week. */
function Plan() {
  const [address] = useSearchParams();
  const wanted = address.get('week');
  const week = weekOf(isDay(wanted) ? wanted : today());
  const [start = '', end = ''] = [week[0], week[6]];
  const { data: meals, error } = useMealPlan(start, end);
  return (
    <div className={styles.page}>
      <PageTitle>{t('plan.title')}</PageTitle>
      <header>
        <h1>{t('plan.title')}</h1>
        <HowItWorks tool="plan" />
        <nav className={styles.week} aria-label={t('plan.title')}>
          <p>{t('plan.week', { start: formatDay(start), end: formatDay(end) })}</p>
          <Link to={`/plan?week=${addDays(start, -7)}`}>{t('plan.previous')}</Link>
          <Link to={`/plan?week=${addDays(start, 7)}`}>{t('plan.next')}</Link>
        </nav>
      </header>
      <TonightNote />
      {error && <p role="alert">{describeProblem(error)}</p>}
      {!meals && !error && <Waiting />}
      {meals && (
        <ol className={styles.days}>
          {week.map((day) => (
            <Day key={day} day={day} meals={meals.filter((meal) => meal.day === day)} />
          ))}
        </ol>
      )}
      <p>
        <Link to="/recipes">{t('plan.find')}</Link>
      </p>
      {meals && meals.length > 0 && <ShopForWeek start={start} end={end} />}
    </div>
  );
}

function Day({ day, meals }: { day: string; meals: Meal[] }) {
  return (
    <li data-today={day === today()}>
      <h2>
        {formatWeekday(day)} <small>{formatDay(day)}</small>
      </h2>
      {meals.length === 0 ? (
        <p className={styles.muted}>{t('plan.empty')}</p>
      ) : (
        <ul className={styles.lines}>
          {meals.map((meal) => (
            <li key={meal.id}>
              <Dish meal={meal} />
            </li>
          ))}
        </ul>
      )}
    </li>
  );
}

function Dish({ meal }: { meal: Meal }) {
  const { recipe, servings, slot, batch } = meal;
  const refresh = useRefreshPlanning();
  const [changing, setChanging] = useState(false);
  const path = { entry_id: meal.id };
  const remove = useMutation({
    mutationFn: () => dataOf(removeMeal({ path })),
    onSuccess: refresh,
  });
  const title = recipe?.title ?? t('plan.gone');
  // At the stove, the whole pot counts. Later, only what is on the table.
  const cooked = batch && batch.kept === null ? batch.cooks : servings;
  const address = cooked === null ? '' : `?servings=${String(cooked)}`;
  return (
    <>
      <div className={styles.line}>
        <span>
          <small>{t(`plan.slot.${slot}`)}</small>
          <br />
          {recipe ? <Link to={`/recipes/${recipe.slug}${address}`}>{title}</Link> : title}
        </span>
        {recipe && (
          <small>
            {servings === null
              ? t('plan.asWritten')
              : `${t('recipe.servings')} ${String(servings)}`}
          </small>
        )}
        <div className={styles.buttons}>
          {recipe && (
            <button
              type="button"
              className="quiet"
              aria-expanded={changing}
              aria-label={t('plan.change.label', { title })}
              onClick={() => {
                setChanging(!changing);
              }}
            >
              {t('plan.change')}
            </button>
          )}
          <button
            type="button"
            className="quiet"
            aria-label={t('plan.remove.label', { title })}
            onClick={() => {
              remove.mutate();
            }}
          >
            {t('plan.remove')}
          </button>
        </div>
      </div>
      {batch && <BatchNote batch={batch} />}
      {remove.error && <p role="alert">{describeProblem(remove.error)}</p>}
      {changing && (
        <Form
          submitLabel={t('plan.save')}
          onSubmit={async (values) => {
            const body = {
              day: values.day,
              slot: values.slot as Meal['slot'],
              ...(values.servings && { servings: Number(values.servings) }),
            };
            await dataOf(changeMeal({ path, body }));
            await refresh();
            setChanging(false);
          }}
        >
          <Field name="day" type="date" label={t('plan.day')} defaultValue={meal.day} required />
          <Field name="slot" label={t('plan.slot')} choices={SLOT_CHOICES} defaultValue={slot} />
          {servings !== null && (
            <Field
              name="servings"
              type="number"
              min={1}
              max={100}
              label={t('plan.servings')}
              defaultValue={servings}
              required
            />
          )}
        </Form>
      )}
    </>
  );
}

function ShopForWeek({ start, end }: { start: string; end: string }) {
  const navigate = useNavigate();
  const refresh = useRefreshPlanning();
  return (
    <section aria-labelledby="shop-title">
      <h2 id="shop-title">{t('plan.shop')}</h2>
      <p>{t('plan.shop.text')}</p>
      <Form
        submitLabel={t('plan.shop.submit')}
        onSubmit={async () => {
          const name = t('plan.shop.name', { start: formatDay(start), end: formatDay(end) });
          const { id } = await dataOf(shopForPlan({ body: { start, end, name } }));
          await refresh();
          await navigate(`/shopping/${id}`);
        }}
      />
    </section>
  );
}
