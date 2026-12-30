import { Link } from 'react-router';

import { Field } from '@/components/forms/Field';
import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { ConfirmButton } from '@/components/ui/ConfirmButton';
import { Waiting } from '@/components/ui/Waiting';
import { hasMessage, joinNames, t } from '@/i18n';
import type { Basket, Estimate, PriceSearch, ShopItem } from '@/lib/api';
import { formatMoney } from '@/i18n/money';

import { ShopForm } from './ShopForm';
import styles from './shops.module.css';
import { type ShopChoice, usePriceSearch } from './useShops';

interface ShopBillProps {
  choice: ShopChoice;
  estimate: Estimate | undefined;
  error: unknown;
  order: Basket;
  signedIn: boolean;
}

const nameShop = ({ name, place }: ShopItem) => (place ? `${name}, ${place}` : name);

/** Choose a shop, and see what the basket costs there. Always an estimate. */
export function ShopBill({ choice, estimate, error, order, signedIn }: ShopBillProps) {
  const { shops, chosen, choose, add, remove } = choice;
  return (
    <section className={styles.bill} aria-labelledby="bill-title">
      <h3 id="bill-title">{t('shop.title')}</h3>
      {!signedIn && (
        <p>
          <Link to="/sign-in" state={{ from: '/basket' }}>
            {t('shop.signIn')}
          </Link>
        </p>
      )}
      {shops?.length === 0 && (
        <>
          <p>{t('shop.first')}</p>
          <ShopForm onAdd={add} />
        </>
      )}
      {shops && shops.length > 0 && (
        <>
          <Field
            name="shop"
            label={t('shop.where')}
            choices={[
              ['', t('shop.nowhere')],
              ...shops.map((shop) => [shop.id, nameShop(shop)] as const),
            ]}
            value={chosen?.id ?? ''}
            onChange={({ target }) => {
              choose(target.value);
            }}
          />
          {Boolean(error) && <p role="alert">{describeProblem(error)}</p>}
          {chosen && !estimate && !error && <Waiting />}
          {chosen && estimate && <Total estimate={estimate} />}
          {chosen && estimate && (
            <Search key={chosen.id} choice={choice} estimate={estimate} order={order} />
          )}
          <details>
            <summary>{t('shop.change')}</summary>
            <ShopForm key={shops.length} onAdd={add} />
            {chosen && (
              <ConfirmButton
                key={chosen.id}
                label={t('shop.remove', { name: chosen.name })}
                question={t('shop.remove.question')}
                confirmLabel={t('shop.remove.yes')}
                onConfirm={() => void remove(chosen.id)}
              />
            )}
          </details>
        </>
      )}
    </section>
  );
}

function Total({ estimate }: { estimate: Estimate }) {
  const { shop, foods, missing, total, used } = estimate;
  return (
    <div className={styles.total} role="status">
      {foods.length > 0 && (
        <>
          <strong>{t('shop.total', { amount: formatMoney(total, shop.currency) })}</strong>
          <p>{t('shop.used', { amount: formatMoney(used, shop.currency) })}</p>
          <p>{t('shop.estimate')}</p>
        </>
      )}
      {foods.length === 0 && missing.length > 0 && <p>{t('shop.unknown')}</p>}
      {foods.length > 0 && missing.length > 0 && (
        <p>{t('shop.missing', { names: joinNames(missing.map(({ name }) => name)) })}</p>
      )}
    </div>
  );
}

/** What to do about the prices that are not known, or too old. */
function Search({
  choice,
  estimate,
  order,
}: {
  choice: ShopChoice;
  estimate: Estimate;
  order: Basket;
}) {
  const { start, result, problem, working } = usePriceSearch(estimate.shop.id, order);
  const incomplete = estimate.missing.length > 0 || estimate.foods.some(({ price }) => price.old);
  if (!incomplete && !result) return null;
  return (
    <div className={styles.search}>
      {choice.canSearch && incomplete && (
        <>
          <Button
            aria-disabled={working}
            onClick={() => {
              if (!working) start();
            }}
          >
            {t('shop.search')}
          </Button>
          <p>{t('shop.search.hint')}</p>
        </>
      )}
      <div role="status">
        {working && <Waiting />}
        {result && <Found result={result} />}
      </div>
      {Boolean(problem) && <p role="alert">{describeProblem(problem)}</p>}
      {incomplete && (
        <p>
          {t('shop.byHand')} <Link to="/account/tokens">{t('shop.program')}</Link>
        </p>
      )}
    </div>
  );
}

function Found({ result: { error, found, not_found } }: { result: PriceSearch }) {
  if (error) {
    // That text speaks about a photo.
    const key = `problem.${error === 'model_refused' ? 'model_invalid' : error}`;
    return <p>{t(hasMessage(key) ? key : 'problem.unexpected')}</p>;
  }
  return (
    <>
      {found.length > 0 && <p>{t('shop.found', { names: joinNames(found) })}</p>}
      {not_found.length > 0 && <p>{t('shop.notFound', { names: joinNames(not_found) })}</p>}
    </>
  );
}
