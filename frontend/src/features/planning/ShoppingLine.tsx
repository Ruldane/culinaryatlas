import { useMutation } from '@tanstack/react-query';
import { useState } from 'react';

import { Field } from '@/components/forms/Field';
import { Form } from '@/components/forms/Form';
import { describeProblem } from '@/components/forms/problems';
import { formatQuantity } from '@/features/recipes/quantity';
import { readMeasure } from '@/features/recipes/units';
import { joinNames, t } from '@/i18n';
import { dataOf, type Item, removeShoppingItem } from '@/lib/api';

import { MeasureFields } from './MeasureFields';
import styles from './ShoppingLine.module.css';
import { useChangeItem, useRefreshPlanning } from './usePlanning';

/** One line: tick it, correct it, or take it out. */
export function ShoppingLine({ listId, item }: { listId: string; item: Item }) {
  const change = useChangeItem(listId);
  const refresh = useRefreshPlanning();
  const [changing, setChanging] = useState(false);
  const remove = useMutation({
    mutationFn: () => dataOf(removeShoppingItem({ path: { list_id: listId, item_id: item.id } })),
    onSuccess: refresh,
  });
  const problem = remove.error ?? change.error;
  const { id, name, bought, sources } = item;
  return (
    <li className={styles.item}>
      <div className={styles.line}>
        <label className={styles.check}>
          <input
            type="checkbox"
            checked={bought}
            onChange={() => {
              change.mutate({ id, bought: !bought });
            }}
          />
          <span>
            <b>{name}</b> {formatQuantity({ ...item, quantity_max: null })}
          </span>
        </label>
        <div className={styles.buttons}>
          {item.at_home && (
            <button
              type="button"
              className="quiet"
              aria-label={t('shopping.buyIt.label', { name })}
              onClick={() => {
                change.mutate({ id, at_home: null });
              }}
            >
              {t('shopping.buyIt')}
            </button>
          )}
          <button
            type="button"
            className="quiet"
            aria-expanded={changing}
            aria-label={t('pantry.change.label', { name })}
            onClick={() => {
              setChanging(!changing);
            }}
          >
            {t('pantry.change')}
          </button>
          <button
            type="button"
            className="quiet"
            aria-label={t('pantry.remove.label', { name })}
            onClick={() => {
              remove.mutate();
            }}
          >
            {t('pantry.remove')}
          </button>
        </div>
      </div>
      {sources.length > 0 && <small>{t('shopping.for', { names: joinNames(sources) })}</small>}
      {problem && <p role="alert">{describeProblem(problem)}</p>}
      {changing && (
        <Form
          submitLabel={t('pantry.save')}
          onSubmit={async (values) => {
            await change.mutateAsync({ id, name: values.name, ...readMeasure(values) });
            setChanging(false);
          }}
        >
          <Field
            name="name"
            label={t('shopping.item')}
            maxLength={200}
            required
            defaultValue={name}
          />
          <MeasureFields quantity={item.quantity} unit={item.unit} />
        </Form>
      )}
    </li>
  );
}
