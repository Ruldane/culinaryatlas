import { useMutation } from '@tanstack/react-query';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { formatQuantity } from '@/i18n/quantity';
import { readMeasure, UNIT_CHOICES } from '@/features/recipes/units';
import { t } from '@/i18n';
import type { Estimate, PricedFood } from '@/lib/api';
import { formatLongDay, toDay } from '@/i18n/days';
import { formatMoney } from '@/i18n/money';

import styles from './shops.module.css';
import { usePrices } from './useShops';

/** The price of one food: what it is, where it comes from, and how to correct it. */
export function PriceNote({ name, estimate }: { name: string; estimate: Estimate }) {
  const { shop } = estimate;
  const food = estimate.foods.find((one) => one.name === name);
  const { note } = usePrices(shop.id);
  // The line and the total come from two answers: one can be a moment late.
  if (!food && !estimate.missing.some((one) => one.name === name)) return null;
  return (
    <details className={styles.note}>
      <summary data-known={Boolean(food)}>
        {food
          ? t('price.about', { amount: formatMoney(food.cost, shop.currency) })
          : t('price.none')}
      </summary>
      {food && <Origin food={food} shop={shop} />}
      <div role="group" aria-label={t('price.edit', { name })}>
        <Form
          submitLabel={t('price.keep')}
          onSubmit={(values) => {
            const { quantity, unit } = readMeasure(values);
            return note({
              food: name,
              price: (values.price ?? '').trim().replace(',', '.'),
              quantity: quantity ?? '1',
              unit,
              loose: values.loose === 'on',
            });
          }}
        >
          <Field
            name="price"
            label={t('price.amount', { currency: shop.currency })}
            inputMode="decimal"
            maxLength={12}
            autoComplete="off"
            required
          />
          <Field
            name="quantity"
            label={t('price.quantity')}
            inputMode="decimal"
            maxLength={12}
            autoComplete="off"
            defaultValue={food?.price.quantity ?? '1'}
            required
          />
          <Field
            name="unit"
            label={t('price.unit')}
            choices={UNIT_CHOICES}
            defaultValue={food?.price.unit ?? ''}
          />
          <label className={styles.loose}>
            <input type="checkbox" name="loose" defaultChecked={food?.price.loose} />
            {t('price.loose')}
          </label>
        </Form>
      </div>
    </details>
  );
}

function Origin({ food, shop }: { food: PricedFood; shop: Estimate['shop'] }) {
  const { price } = food;
  const { forget } = usePrices(shop.id);
  const forgetting = useMutation({ mutationFn: () => forget(price.id) });
  const pack = formatQuantity({ ...price, quantity_max: null });
  return (
    <div className={styles.origin}>
      <p>
        {price.product && `${price.product}. `}
        {t(price.loose ? 'price.loose.each' : 'price.pack', {
          amount: formatMoney(price.price, shop.currency),
          pack,
        })}
        {food.packs !== null && food.packs > 1 && ` ${t('price.packs', { count: food.packs })}`}
      </p>
      {food.rough && <p>{t('price.rough')}</p>}
      <p>
        {t(`price.by.${price.found_by}`, { day: formatLongDay(toDay(new Date(price.found_on))) })}{' '}
        {price.source && (
          <a href={price.source} rel="external noreferrer nofollow">
            {new URL(price.source).hostname.replace(/^www\./, '')}
          </a>
        )}
      </p>
      {price.basis === 'other' && <p>{t('price.other')}</p>}
      {price.old && <p>{t('price.old')}</p>}
      {forgetting.error && <p role="alert">{describeProblem(forgetting.error)}</p>}
      <Button
        variant="secondary"
        aria-label={t('price.forget.label', { name: food.name })}
        aria-disabled={forgetting.isPending}
        onClick={() => {
          if (!forgetting.isPending) forgetting.mutate();
        }}
      >
        {t('price.forget')}
      </Button>
    </div>
  );
}
