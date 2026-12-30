import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { describeProblem } from '@/components/forms/problems';
import { useCurrentUser } from '@/features/accounts/useSession';
import { joinNames, t } from '@/i18n';
import { costPlate, dataOf, type PlateCost as Cost } from '@/lib/api';
import { formatMoney } from '@/i18n/money';

import styles from './PlateCost.module.css';
import { useShops } from './useShops';

interface PlateCostProps {
  slug: string;
  servings: number | null;
}

/** What one plate costs with the prices of the shop that the person chose. */
export function PlateCost({ slug, servings }: PlateCostProps) {
  const signedIn = Boolean(useCurrentUser());
  const { shops, chosen, choose } = useShops(signedIn);
  const { data: cost, error } = useQuery({
    queryKey: ['plate', chosen?.id, slug, servings],
    queryFn: ({ signal }) =>
      dataOf(
        costPlate({
          path: { shop_id: chosen?.id ?? '', slug },
          query: { servings: servings ?? undefined },
          signal,
        }),
      ),
    enabled: Boolean(chosen),
    placeholderData: (previous, query) =>
      query?.queryKey[1] === chosen?.id ? previous : undefined,
  });
  if (!shops) return null;
  return (
    <details className={styles.plate}>
      <summary>{describe(cost)}</summary>
      {shops.length === 0 ? (
        <p>
          {t('plate.noShop')} <Link to="/receipt">{t('receipt.title')}</Link>
        </p>
      ) : (
        <Field
          name="plate-shop"
          label={t('shop.where')}
          choices={[['', t('shop.nowhere')], ...shops.map(({ id, name }) => [id, name] as const)]}
          value={chosen?.id ?? ''}
          onChange={({ target }) => {
            choose(target.value);
          }}
        />
      )}
      {error && <p role="alert">{describeProblem(error)}</p>}
      {cost && <Detail cost={cost} />}
    </details>
  );
}

function describe(cost: Cost | undefined): string {
  if (!cost || cost.foods.length === 0) return t('plate.title');
  const { currency } = cost.shop;
  const amount = formatMoney(cost.plate ?? cost.dish, currency);
  const name = cost.missing.length > 0 ? 'more' : 'about';
  return t(cost.plate ? `plate.${name}` : `plate.dish.${name}`, { amount });
}

function Detail({ cost }: { cost: Cost }) {
  const { shop, foods, missing, staples, dish, servings } = cost;
  if (foods.length === 0) {
    return (
      <p>
        {t('plate.unknown')} <Link to="/receipt">{t('receipt.title')}</Link>
      </p>
    );
  }
  return (
    <>
      <p>
        {servings
          ? t('plate.whole', { amount: formatMoney(dish, shop.currency), count: servings })
          : t('plate.noServings')}
      </p>
      <ul>
        {foods.map(({ name, cost: amount, rough, old }) => (
          <li key={name}>
            <span>
              {name}
              {rough && <small> {t('plate.rough')}</small>}
              {old && <small> {t('plate.old')}</small>}
            </span>
            <b>{formatMoney(amount, shop.currency)}</b>
          </li>
        ))}
      </ul>
      {missing.length > 0 && (
        <p>{t('shop.missing', { names: joinNames(missing.map(({ name }) => name)) })}</p>
      )}
      {staples.length > 0 && <p>{t('plate.staples', { names: joinNames(staples) })}</p>}
    </>
  );
}
