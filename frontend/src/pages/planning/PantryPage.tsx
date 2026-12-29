import { useMutation, useQuery } from '@tanstack/react-query';
import { useState } from 'react';
import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { LeftOutNote } from '@/features/household/LeftOutNote';
import { MatchLines } from '@/features/household/MatchLines';
import { MeasureFields } from '@/features/planning/MeasureFields';
import { PANTRY_MATCHES, usePantry, useRefreshPlanning } from '@/features/planning/usePlanning';
import { formatQuantity } from '@/features/recipes/quantity';
import { RecipeRows } from '@/features/recipes/RecipeRows';
import { readMeasure } from '@/features/recipes/units';
import { HowItWorks } from '@/features/help/HowItWorks';
import { joinNames, t } from '@/i18n';
import {
  addToPantry,
  changePantryItem,
  dataOf,
  matchPantry,
  type PantryEntry,
  removePantryItem,
} from '@/lib/api';
import { daysBetween, formatDay, today } from '@/lib/days';

import styles from './planning.module.css';

const SOON_DAYS = 3;
const PLACES = [
  ['shelf', t('pantry.place.shelf')],
  ['freezer', t('pantry.place.freezer')],
] as const;

export function PantryPage() {
  return <RequireUser>{() => <Pantry />}</RequireUser>;
}

function Pantry() {
  const { data: pantry, error } = usePantry();
  const items = pantry?.items;
  const refresh = useRefreshPlanning();
  // A new form after each item, with the first field ready for the next one.
  const [added, setAdded] = useState(0);
  return (
    <div className={styles.page}>
      <PageTitle>{t('pantry.title')}</PageTitle>
      <header>
        <h1>{t('pantry.title')}</h1>
        <HowItWorks tool="pantry" />
        {pantry?.reads_photos && <Link to="/pantry/photo">{t('shelf.link')}</Link>}
      </header>
      <div className={styles.label}>
        <Form
          key={added}
          submitLabel={t('pantry.add')}
          onSubmit={async (values) => {
            await dataOf(addToPantry({ body: { items: [readItem(values)] } }));
            await refresh();
            setAdded(added + 1);
          }}
        >
          <ItemFields focused={added > 0} />
        </Form>
      </div>
      {error && <p role="alert">{describeProblem(error)}</p>}
      {items ? <Shelves items={items} /> : !error && <Waiting />}
      {items && items.length > 0 && <Meals />}
    </div>
  );
}

function readItem(values: Record<string, string>) {
  const { name = '', expires_on, place } = values;
  return {
    name,
    ...readMeasure(values),
    expires_on: expires_on ? expires_on : null,
    frozen: place === 'freezer',
  };
}

function ItemFields({ item, focused }: { item?: PantryEntry; focused: boolean }) {
  return (
    <div className={styles.fields}>
      <Field
        name="name"
        label={t('pantry.name')}
        maxLength={60}
        required
        autoComplete="off"
        defaultValue={item?.name}
        ref={(field: HTMLInputElement | null) => {
          if (focused) field?.focus();
        }}
      />
      <MeasureFields quantity={item?.quantity} unit={item?.unit} />
      <Field
        name="expires_on"
        type="date"
        label={t('pantry.date')}
        defaultValue={item?.expires_on ?? ''}
      />
      <Field
        name="place"
        label={t('pantry.place')}
        choices={PLACES}
        defaultValue={item?.frozen ? 'freezer' : 'shelf'}
      />
    </div>
  );
}

function Shelves({ items }: { items: PantryEntry[] }) {
  if (items.length === 0) return <p>{t('pantry.empty')}</p>;
  return (
    <section aria-labelledby="shelves-title">
      <h2 id="shelves-title">{t('pantry.items')}</h2>
      <ul className={styles.lines}>
        {items.map((item) => (
          <li key={item.id}>
            <Jar item={item} />
          </li>
        ))}
      </ul>
    </section>
  );
}

function Jar({ item }: { item: PantryEntry }) {
  const refresh = useRefreshPlanning();
  const [changing, setChanging] = useState(false);
  const path = { item_id: item.id };
  const remove = useMutation({
    mutationFn: () => dataOf(removePantryItem({ path })),
    onSuccess: refresh,
  });
  if (changing) {
    return (
      <div className={styles.label}>
        <Form
          submitLabel={t('pantry.save')}
          onSubmit={async (values) => {
            await dataOf(changePantryItem({ path, body: readItem(values) }));
            await refresh();
            setChanging(false);
          }}
        >
          <ItemFields item={item} focused />
        </Form>
        <button
          type="button"
          className="quiet"
          onClick={() => {
            setChanging(false);
          }}
        >
          {t('pantry.keep')}
        </button>
      </div>
    );
  }
  return (
    <div className={styles.line}>
      <span>
        <b>{item.name}</b> {formatQuantity({ ...item, quantity_max: null })}
      </span>
      {item.frozen && <small>{t('pantry.frozen')}</small>}
      {item.expires_on && <DateNote day={item.expires_on} />}
      {remove.error && <p role="alert">{describeProblem(remove.error)}</p>}
      <div className={styles.buttons}>
        <button
          type="button"
          className="quiet"
          aria-label={t('pantry.change.label', { name: item.name })}
          onClick={() => {
            setChanging(true);
          }}
        >
          {t('pantry.change')}
        </button>
        <button
          type="button"
          className="quiet"
          aria-label={t('pantry.remove.label', { name: item.name })}
          onClick={() => {
            remove.mutate();
          }}
        >
          {t('pantry.remove')}
        </button>
      </div>
    </div>
  );
}

/** The date is the one of the person. The site never says whether food is still good. */
function DateNote({ day }: { day: string }) {
  const left = daysBetween(today(), day);
  const date = formatDay(day);
  if (left < 0) return <small data-date="over">{t('pantry.date.over', { date })}</small>;
  if (left === 0) return <small data-date="soon">{t('pantry.date.today')}</small>;
  if (left <= SOON_DAYS) return <small data-date="soon">{t('pantry.date.soon', { date })}</small>;
  return <small>{t('pantry.date.later', { date })}</small>;
}

function Meals() {
  const { data, error } = useQuery({
    queryKey: PANTRY_MATCHES,
    queryFn: ({ signal }) => dataOf(matchPantry({ signal })),
  });
  if (error) return <p role="alert">{describeProblem(error)}</p>;
  if (!data) return <Waiting />;
  const matches = new Map(data.items.map((match) => [match.recipe.slug, match]));
  return (
    <section aria-labelledby="meals-title">
      <h2 id="meals-title">{t('pantry.meals')}</h2>
      <div className={styles.notes}>
        <LeftOutNote groups={data.left_out_groups} foods={data.left_out_foods} />
        {data.past_date.length > 0 && (
          <p>{t('pantry.meals.past', { names: joinNames(data.past_date) })}</p>
        )}
        {data.items.length === 0 && <p>{t('pantry.meals.empty')}</p>}
      </div>
      <RecipeRows
        recipes={data.items.map(({ recipe }) => recipe)}
        action={({ slug }) => {
          const match = matches.get(slug);
          return match && <MatchLines match={match} />;
        }}
      />
    </section>
  );
}
