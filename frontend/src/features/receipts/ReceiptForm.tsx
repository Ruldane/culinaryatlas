import { useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { Button } from '@/components/ui/Button';
import { useRefreshPlanning } from '@/features/planning/usePlanning';
import { readMeasure, UNIT_CHOICES } from '@/features/recipes/units';
import { ShopForm } from '@/features/shops/ShopForm';
import { useShops } from '@/features/shops/useShops';
import { t } from '@/i18n';
import {
  dataOf,
  keepReceipt,
  type PutAway,
  type ReceiptLine,
  type ShopItem,
  type SeenLine,
} from '@/lib/api';
import { addDays, today } from '@/i18n/days';

import styles from './receipts.module.css';

const PLACES = [
  ['shelf', t('pantry.place.shelf')],
  ['freezer', t('pantry.place.freezer')],
] as const;

const BLANK: SeenLine = {
  name: '',
  product: '',
  packs: 1,
  quantity: null,
  unit: null,
  price: null,
  loose: false,
  sure: true,
};

interface ReceiptFormProps {
  lines: SeenLine[];
  /** What stands at the top of the paper. */
  shop?: string;
  day?: string | null;
  onKept: (kept: PutAway) => void;
}

const plain = (text: string) => text.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, '');

/** The shop of the person whose name stands on the receipt. */
function findShop(shops: ShopItem[], printed: string): ShopItem | undefined {
  const words = plain(printed);
  return shops.find(({ name }) => {
    const own = plain(name);
    return words !== '' && own !== '' && (words.includes(own) || own.includes(words));
  });
}

/** Every line can be corrected. Nothing is kept before the button at the end. */
export function ReceiptForm({ lines: read, shop = '', day, onKept }: ReceiptFormProps) {
  const refresh = useRefreshPlanning();
  const queries = useQueryClient();
  const { shops, chosen, add } = useShops(true);
  const [lines, setLines] = useState(read.length > 0 ? read : [BLANK]);
  const [ticked, setTicked] = useState(() => lines.map(({ sure }) => sure));
  const [place, setPlace] = useState<string>();
  if (!shops) return null;
  const guessed = findShop(shops, shop)?.id ?? (shop ? '' : (chosen?.id ?? ''));
  const shopId = place ?? guessed;
  const currency = shops.find(({ id }) => id === shopId)?.currency;
  return (
    <>
      <details open={shops.length === 0}>
        <summary>{t('receipt.newShop')}</summary>
        <ShopForm
          key={shops.length}
          onAdd={async (wanted) => {
            setPlace((await add(wanted)).id);
          }}
        />
      </details>
      <Form
        submitLabel={t('receipt.keep')}
        onSubmit={async (values) => {
          const body = {
            shop_id: shopId || null,
            day: values.day ? values.day : null,
            lines: lines.flatMap((line, index) =>
              ticked[index] ? [readLine(values, line, index)] : [],
            ),
          };
          if (body.lines.length === 0) return;
          const kept = await dataOf(keepReceipt({ body }));
          await Promise.all([
            refresh(),
            queries.invalidateQueries({ queryKey: ['estimate'] }),
            queries.invalidateQueries({ queryKey: ['plate'] }),
          ]);
          onKept(kept);
        }}
      >
        <div className={styles.top}>
          <Field
            name="shop"
            label={t('receipt.shop')}
            hint={shop ? t('receipt.printed', { name: shop }) : undefined}
            choices={[
              ['', t('receipt.noShop')],
              ...shops.map(
                ({ id, name, place: town }) => [id, town ? `${name}, ${town}` : name] as const,
              ),
            ]}
            value={shopId}
            onChange={({ target }) => {
              setPlace(target.value);
            }}
          />
          <Field
            name="day"
            label={t('receipt.day')}
            type="date"
            defaultValue={day ?? today()}
            min={addDays(today(), -365)}
            max={today()}
          />
        </div>
        <ul className={styles.lines}>
          {lines.map((line, index) => (
            <li key={index}>
              <Line
                index={index}
                line={line}
                currency={currency}
                ticked={ticked[index] === true}
                onTick={(on) => {
                  setTicked(ticked.with(index, on));
                }}
              />
            </li>
          ))}
        </ul>
        <div>
          <Button
            variant="secondary"
            onClick={() => {
              setLines([...lines, BLANK]);
              setTicked([...ticked, true]);
            }}
          >
            {t('receipt.more')}
          </Button>
        </div>
        {!ticked.includes(true) && <p>{t('shelf.tick')}</p>}
      </Form>
    </>
  );
}

function readLine(values: Record<string, string>, line: SeenLine, index: number): ReceiptLine {
  const read = (name: string) => (values[`${String(index)}.${name}`] ?? '').trim();
  const price = read('price').replace(',', '.');
  return {
    name: read('name'),
    product: line.product,
    packs: Number(read('packs')) || 1,
    ...readMeasure({ quantity: read('quantity'), unit: read('unit') }),
    price: price === '' ? null : price,
    loose: line.loose,
    frozen: read('place') === 'freezer',
  };
}

interface LineProps {
  index: number;
  line: SeenLine;
  currency: string | undefined;
  ticked: boolean;
  onTick: (on: boolean) => void;
}

function Line({ index, line, currency, ticked, onTick }: LineProps) {
  const name = (field: string) => `${String(index)}.${field}`;
  const title = line.name || t('receipt.line', { number: index + 1 });
  return (
    <fieldset>
      <legend>
        <label className={styles.tick}>
          <input
            type="checkbox"
            checked={ticked}
            onChange={({ target }) => {
              onTick(target.checked);
            }}
          />
          <span>{t('shelf.sure', { name: title })}</span>
        </label>
      </legend>
      {(line.product || !line.sure) && (
        <p>
          <small>
            {line.product && t('receipt.product', { words: line.product })}{' '}
            {!line.sure && t('shelf.unsure')}
          </small>
        </p>
      )}
      <div className={styles.fields}>
        <Field
          name={name('name')}
          label={t('shelf.name')}
          defaultValue={line.name}
          maxLength={60}
          required={ticked}
        />
        <Field
          name={name('packs')}
          label={t('receipt.packs')}
          type="number"
          min={1}
          max={100}
          defaultValue={line.packs}
        />
        <Field
          name={name('quantity')}
          label={t('receipt.each')}
          inputMode="decimal"
          maxLength={12}
          autoComplete="off"
          defaultValue={line.quantity ?? ''}
        />
        <Field
          name={name('unit')}
          label={t('pantry.unit')}
          choices={UNIT_CHOICES}
          defaultValue={line.unit ?? ''}
        />
        <Field
          name={name('price')}
          label={currency ? t('receipt.price.in', { currency }) : t('receipt.price')}
          inputMode="decimal"
          maxLength={12}
          autoComplete="off"
          defaultValue={line.price ?? ''}
        />
        <Field
          name={name('place')}
          label={t('pantry.place')}
          choices={PLACES}
          defaultValue="shelf"
        />
      </div>
    </fieldset>
  );
}
