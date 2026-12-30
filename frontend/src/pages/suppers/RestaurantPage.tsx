import { useId, useState } from 'react';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { LinkToSend } from '@/components/links/LinkToSend';
import { Button } from '@/components/ui/Button';
import { RequireUser } from '@/features/accounts/RequireUser';
import { ToolPage } from '@/features/kitchen/ToolPage';
import { RecipePicker } from '@/features/recipes/RecipePicker';
import { type Coin, COINS } from '@/features/suppers/coins';
import { MenuCard } from '@/features/suppers/MenuCard';
import { MyRestaurant } from '@/features/suppers/MyRestaurant';
import { useOpenSupper, useSuppers } from '@/features/suppers/useSuppers';
import { t } from '@/i18n';
import type { Me } from '@/lib/api';
import { addDays, today } from '@/i18n/days';

import styles from './suppers.module.css';

const MOST_DISHES = 8;

interface Dish {
  slug: string;
  title: string;
  price: number;
}

export function RestaurantPage() {
  return <RequireUser>{(user) => <Restaurants user={user} />}</RequireUser>;
}

function Restaurants({ user }: { user: Me }) {
  const { data: suppers, error } = useSuppers();
  return (
    <ToolPage
      tool="suppers"
      title={t('supper.title')}
      text={t('supper.text')}
      className={styles.page}
    >
      <Opening host={user.display_name} />
      {error && <p role="alert">{describeProblem(error)}</p>}
      {suppers && suppers.length > 0 && (
        <section className={styles.mine} aria-labelledby="mine-title">
          <h2 id="mine-title">{t('supper.mine')}</h2>
          {suppers.map((supper) => (
            <MyRestaurant key={supper.id} supper={supper} />
          ))}
        </section>
      )}
    </ToolPage>
  );
}

function Opening({ host }: { host: string }) {
  const id = useId();
  const open = useOpenSupper();
  const [name, setName] = useState('');
  const [evening, setEvening] = useState(() => `${addDays(today(), 7)}T19:30`);
  const [coin, setCoin] = useState<Coin>('smiles');
  const [dishes, setDishes] = useState<Dish[]>([]);
  if (open.data) {
    return (
      <section className={styles.opened} aria-label={t('supper.opened')}>
        <h2>{t('supper.opened')}</h2>
        <LinkToSend
          text={t('supper.link')}
          page="/table-for-you"
          secret={open.data.secret}
          subject={t('supper.mail', { name: open.data.supper.name })}
        />
      </section>
    );
  }
  const change = (slug: string, price: number) => {
    setDishes(dishes.map((dish) => (dish.slug === slug ? { ...dish, price } : dish)));
  };
  return (
    <section className={styles.opening} aria-label={t('supper.open')}>
      <div className={styles.preview} role="region" aria-label={t('supper.preview')}>
        <MenuCard
          name={name}
          host={host}
          opensAt={evening}
          coin={coin}
          dishes={dishes}
          tools={(slug) => (
            <span className={styles.price}>
              <input
                type="number"
                min={0}
                max={99}
                aria-label={t('supper.price', {
                  dish: dishes.find((dish) => dish.slug === slug)?.title ?? '',
                })}
                value={dishes.find((dish) => dish.slug === slug)?.price ?? 0}
                onChange={({ target }) => {
                  change(slug, Math.min(99, Math.max(0, Math.trunc(target.valueAsNumber || 0))));
                }}
              />
              <Button
                variant="secondary"
                onClick={() => {
                  setDishes(dishes.filter((dish) => dish.slug !== slug));
                }}
              >
                {t('supper.remove')}
              </Button>
            </span>
          )}
        />
      </div>
      <div className={styles.kitchen}>
        {dishes.length < MOST_DISHES && (
          <RecipePicker
            // A new one for each dish: its words start empty again.
            key={dishes.length}
            label={t('supper.dish')}
            chosen={null}
            onChoose={(recipe) => {
              if (recipe && !dishes.some((dish) => dish.slug === recipe.slug)) {
                setDishes([...dishes, { slug: recipe.slug, title: recipe.title, price: 3 }]);
              }
            }}
          />
        )}
        <Form
          submitLabel={t('supper.open')}
          onSubmit={({ seats = '' }) =>
            open.mutateAsync({
              name,
              opens_at: new Date(evening).toISOString(),
              seats: Number(seats),
              coin,
              dishes: dishes.map(({ slug, price }) => ({ slug, price })),
            })
          }
        >
          <Field
            name="name"
            label={t('supper.name')}
            maxLength={40}
            required
            value={name}
            onChange={({ target }) => {
              setName(target.value);
            }}
          />
          <Field
            name="opens_at"
            type="datetime-local"
            label={t('supper.evening')}
            required
            value={evening}
            onChange={({ target }) => {
              setEvening(target.value);
            }}
          />
          <Field
            name="seats"
            type="number"
            min={1}
            max={30}
            label={t('supper.seats')}
            defaultValue="6"
            required
          />
          <fieldset className={styles.coins}>
            <legend>{t('supper.coin')}</legend>
            {COINS.map((kind) => (
              <label key={kind} htmlFor={`${id}-${kind}`}>
                <input
                  id={`${id}-${kind}`}
                  type="radio"
                  name="coin"
                  checked={coin === kind}
                  onChange={() => {
                    setCoin(kind);
                  }}
                />
                {t(`coin.${kind}`)}
              </label>
            ))}
          </fieldset>
        </Form>
      </div>
    </section>
  );
}
