import { useMutation } from '@tanstack/react-query';
import { useState } from 'react';

import { Choices } from '@/components/forms/Choices';
import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { PageTitle } from '@/components/ui/PageTitle';
import { LeftOutNote } from '@/features/household/LeftOutNote';
import { ALLERGENS, OTHER_GROUPS, readList } from '@/features/household/usePreferences';
import { RecipeRows } from '@/features/recipes/RecipeRows';
import { HowItWorks } from '@/features/help/HowItWorks';
import { joinNames, t } from '@/i18n';
import { dataOf, type FoodGroup, setTable, type TableAnswer, type TableDish } from '@/lib/api';

import styles from './table.module.css';

const MOST_GUESTS = 20;
const GROUPS = [...OTHER_GROUPS, ...ALLERGENS].map(
  (group) => [group, t(`group.${group}`)] as const,
);

interface Seat {
  id: number;
  groups: readonly FoodGroup[];
}

interface Answer extends TableAnswer {
  names: string[];
}

/** Dishes for a table where nobody eats the same. The names never leave this page. */
export function TablePage() {
  const [seats, setSeats] = useState<Seat[]>([{ id: 1, groups: [] }]);
  const find = useMutation({
    mutationFn: async (values: Record<string, string>): Promise<Answer> => {
      const guests = seats.map(({ id, groups }) => ({
        groups: [...groups],
        foods: readList(values[`foods.${String(id)}`] ?? ''),
      }));
      const names = seats.map(
        ({ id }, place) =>
          values[`name.${String(id)}`]?.trim() || t('table.guest', { number: place + 1 }),
      );
      return { ...(await dataOf(setTable({ body: { guests } }))), names };
    },
  });
  return (
    <div className={styles.page}>
      <PageTitle>{t('table.title')}</PageTitle>
      <header>
        <h1>{t('table.title')}</h1>
        <HowItWorks tool="table" />
        <p>{t('table.text')}</p>
      </header>
      <Form submitLabel={t('table.submit')} onSubmit={(values) => find.mutateAsync(values)}>
        <ul className={styles.guests}>
          {seats.map((seat, place) => (
            <GuestSeat
              key={seat.id}
              seat={seat}
              number={place + 1}
              alone={seats.length === 1}
              onGroups={(groups) => {
                setSeats(seats.map((one) => (one.id === seat.id ? { ...one, groups } : one)));
              }}
              onRemove={() => {
                setSeats(seats.filter(({ id }) => id !== seat.id));
              }}
            />
          ))}
        </ul>
        {seats.length < MOST_GUESTS && (
          <button
            type="button"
            className="quiet"
            onClick={() => {
              const id = Math.max(0, ...seats.map((seat) => seat.id)) + 1;
              setSeats([...seats, { id, groups: [] }]);
            }}
          >
            {t('table.add')}
          </button>
        )}
      </Form>
      {find.data && <Results answer={find.data} />}
    </div>
  );
}

interface GuestSeatProps {
  seat: Seat;
  number: number;
  alone: boolean;
  onGroups: (groups: readonly FoodGroup[]) => void;
  onRemove: () => void;
}

function GuestSeat({ seat, number, alone, onGroups, onRemove }: GuestSeatProps) {
  const title = t('table.guest', { number });
  return (
    <li>
      <h2>{title}</h2>
      <Field
        name={`name.${String(seat.id)}`}
        label={t('table.name')}
        maxLength={40}
        autoComplete="off"
      />
      <Choices
        title={t('table.groups')}
        options={GROUPS}
        chosen={seat.groups}
        onChange={onGroups}
      />
      <Field
        name={`foods.${String(seat.id)}`}
        label={t('table.foods')}
        hint={t('table.foods.hint')}
        autoComplete="off"
      />
      {!alone && (
        <button type="button" className="quiet" onClick={onRemove}>
          {t('table.remove', { name: title })}
        </button>
      )}
    </li>
  );
}

function Results({ answer }: { answer: Answer }) {
  const { suits, almost, names, left_out_groups, left_out_foods } = answer;
  return (
    <div className={styles.results} aria-live="polite">
      <p className={styles.warning}>{t('table.warning')}</p>
      <LeftOutNote groups={left_out_groups} foods={left_out_foods} />
      <section aria-labelledby="suits-title">
        <h2 id="suits-title">{t('table.suits')}</h2>
        {suits.length === 0 && <p>{t('table.suits.none')}</p>}
        <Dishes dishes={suits} names={names} />
      </section>
      {almost.length > 0 && (
        <section aria-labelledby="almost-title">
          <h2 id="almost-title">{t('table.almost')}</h2>
          <Dishes dishes={almost} names={names} />
        </section>
      )}
    </div>
  );
}

function Dishes({ dishes, names }: { dishes: TableDish[]; names: string[] }) {
  const bySlug = new Map(dishes.map((dish) => [dish.recipe.slug, dish]));
  return (
    <RecipeRows
      recipes={dishes.map(({ recipe }) => recipe)}
      action={({ slug }) => {
        const dish = bySlug.get(slug);
        if (!dish) return null;
        return (
          <>
            {dish.conflicts.map(({ guest, lines }) => (
              <p key={guest}>
                <strong>
                  {t('table.conflict', { name: names[guest] ?? '', foods: joinNames(lines) })}
                </strong>
              </p>
            ))}
            {dish.unchecked.length > 0 && (
              <p>{t('table.unchecked', { names: joinNames(dish.unchecked) })}</p>
            )}
          </>
        );
      }}
    />
  );
}
