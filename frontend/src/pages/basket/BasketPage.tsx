import { useMutation } from '@tanstack/react-query';
import { useState } from 'react';
import { Link, useNavigate } from 'react-router';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { useCurrentUser } from '@/features/accounts/useSession';
import { type BasketItem, emptyBasket, takeOut, useBasket } from '@/features/basket/basket';
import { BasketAisles } from '@/features/basket/BasketAisles';
import { ServingsStepper } from '@/features/basket/ServingsStepper';
import { downloadBasket, toOrder, useBasketLines } from '@/features/basket/useBasketLines';
import { HowItWorks } from '@/features/help/HowItWorks';
import { useRefreshPlanning } from '@/features/planning/usePlanning';
import { EmptyPlate } from '@/features/pictures/EmptyPlate';
import { PriceNote } from '@/features/shops/PriceNote';
import { ShopBill } from '@/features/shops/ShopBill';
import { useEstimate, useShops } from '@/features/shops/useShops';
import { joinNames, t } from '@/i18n';
import { type Basket, dataOf, keepBasket } from '@/lib/api';
import { formatDay, today } from '@/lib/days';

import styles from './BasketPage.module.css';

/** The recipes to shop for, and all that they need, aisle by aisle. */
export function BasketPage() {
  const items = useBasket();
  return (
    <div className={styles.page}>
      <PageTitle>{t('basket.title')}</PageTitle>
      <h1>{t('basket.title')}</h1>
      <HowItWorks tool="basket" />
      {items.length > 0 ? <Filled items={items} /> : <Empty />}
    </div>
  );
}

function Empty() {
  return (
    <EmptyPlate foods={['tomato', 'carrot', 'bread', 'lemon', 'cheese']}>
      <p>{t('basket.empty')}</p>
      <p>
        <Link className="button" to="/recipes">
          {t('basket.find')}
        </Link>
      </p>
    </EmptyPlate>
  );
}

function Filled({ items }: { items: readonly BasketItem[] }) {
  const user = useCurrentUser();
  const [usePantry, setUsePantry] = useState(true);
  const order = toOrder(items, usePantry);
  const { data, error } = useBasketLines(order);
  const choice = useShops(Boolean(user));
  const shopId = choice.chosen?.id;
  const bill = useEstimate(shopId, order);
  const estimate = shopId ? bill.data : undefined;
  // Pushed from a list, a recipe comes for as many people as it was written for.
  const written = new Map(data?.dishes.map(({ slug, servings }) => [slug, servings]));
  const titles = new Map(items.map(({ slug, title }) => [slug, title]));
  return (
    <div className={styles.columns}>
      <section className={styles.dishes} aria-labelledby="dishes-title">
        <h2 id="dishes-title">{t('basket.dishes')}</h2>
        <ul>
          {items.map((item) => (
            <li key={item.slug}>
              <Link to={`/recipes/${item.slug}`}>{item.title}</Link>
              <ServingsStepper
                item={{ ...item, servings: item.servings ?? written.get(item.slug) ?? null }}
              />
              <button
                type="button"
                className="quiet"
                aria-label={t('basket.remove.label', { title: item.title })}
                onClick={() => {
                  takeOut(item.slug);
                }}
              >
                {t('basket.remove')}
              </button>
            </li>
          ))}
        </ul>
        {items.length > 1 && (
          <p>
            <Link to={`/timeline?${items.map(({ slug }) => `slug=${slug}`).join('&')}`}>
              {t('basket.together')}
            </Link>
          </p>
        )}
        <ConfirmButton
          label={t('basket.clear')}
          question={t('basket.clear.question')}
          confirmLabel={t('basket.clear.yes')}
          onConfirm={emptyBasket}
        />
      </section>
      <section className={styles.paper} aria-labelledby="lines-title">
        <h2 id="lines-title">{t('basket.lines')}</h2>
        {user && (
          <label className={styles.pantry}>
            <input
              type="checkbox"
              checked={usePantry}
              onChange={({ target }) => {
                setUsePantry(target.checked);
              }}
            />
            {t('basket.pantry')}
          </label>
        )}
        {error && <p role="alert">{describeProblem(error)}</p>}
        {!data && !error && <Waiting />}
        {data && data.gone.length > 0 && (
          <p role="status">
            {t('basket.gone', {
              names: joinNames(data.gone.map((slug) => titles.get(slug) ?? slug)),
            })}
          </p>
        )}
        <ShopBill
          choice={choice}
          estimate={estimate}
          error={bill.error}
          order={order}
          signedIn={Boolean(user)}
        />
        {data && (
          <BasketAisles
            lines={data.lines}
            price={estimate && ((name) => <PriceNote name={name} estimate={estimate} />)}
          />
        )}
        {data && <Take order={order} shopId={shopId} signedIn={Boolean(user)} />}
      </section>
    </div>
  );
}

interface TakeProps {
  order: Basket;
  shopId: string | undefined;
  signedIn: boolean;
}

/** Ways to carry the list to the shop. */
function Take({ order, shopId, signedIn }: TakeProps) {
  const navigate = useNavigate();
  const refresh = useRefreshPlanning();
  const print = useMutation({ mutationFn: () => downloadBasket(order, shopId) });
  return (
    <div className={styles.take}>
      <button
        type="button"
        aria-disabled={print.isPending}
        onClick={() => {
          if (!print.isPending) print.mutate();
        }}
      >
        {t('basket.pdf')}
      </button>
      <p role="status">{print.isSuccess && t('basket.pdf.done')}</p>
      {print.error && <p role="alert">{describeProblem(print.error)}</p>}
      {signedIn ? (
        <details>
          <summary>{t('basket.keep')}</summary>
          <Form
            submitLabel={t('basket.keep.submit')}
            onSubmit={async ({ name = '' }) => {
              const { id } = await dataOf(keepBasket({ body: { ...order, name } }));
              await refresh();
              await navigate(`/shopping/${id}`);
            }}
          >
            <Field
              name="name"
              label={t('basket.keep.name')}
              defaultValue={t('basket.keep.default', { day: formatDay(today()) })}
              maxLength={80}
              required
            />
          </Form>
        </details>
      ) : (
        <p>
          <Link to="/sign-in" state={{ from: '/basket' }}>
            {t('basket.keep.signIn')}
          </Link>
        </p>
      )}
    </div>
  );
}
