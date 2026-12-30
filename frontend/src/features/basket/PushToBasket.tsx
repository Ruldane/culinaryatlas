import { useRef, useState } from 'react';
import { Link } from 'react-router';

import { Button } from '@/components/ui/Button';
import { FoodPicture } from '@/features/pictures/FoodPicture';
import { picturesOf } from '@/features/pictures/pictureOf';
import { t } from '@/i18n';

import { type BasketItem, pushToBasket, useBasket } from './basket';
import styles from './basket.module.css';
import { flyToBasket } from './flight';

interface PushToBasketProps {
  item: BasketItem;
  /** Names of the ingredients: their drawings wait in the button, then fly. */
  foods?: readonly string[];
  /** A small button for the lines of a list. */
  small?: boolean;
}

/** Add what a recipe needs to the shopping basket. */
export function PushToBasket({ item, foods = [], small = false }: PushToBasketProps) {
  const drawings = useRef<HTMLSpanElement>(null);
  const [full, setFull] = useState(false);
  const inside = useBasket().find(({ slug }) => slug === item.slug);
  const label = t(inside ? 'basket.pushed.label' : 'basket.push.label', { title: item.title });
  return (
    <div className={small ? styles.pushSmall : styles.push}>
      <Button
        variant={small ? 'secondary' : 'primary'}
        aria-label={small ? label : undefined}
        onClick={() => {
          const taken = pushToBasket(item);
          setFull(!taken);
          if (taken) flyToBasket(drawings.current?.children ?? []);
        }}
      >
        <span ref={drawings} className={styles.foods} aria-hidden="true">
          {picturesOf(foods, 4).map((food) => (
            <FoodPicture key={food} food={food} />
          ))}
          {small && <BasketDrawing />}
        </span>
        {!small && t('basket.push')}
      </Button>
      {small ? (
        <span>{full ? t('basket.full') : inside && t('basket.inside')}</span>
      ) : (
        <p role="status">
          {full && t('basket.full')}
          {inside && !full && <Inside inside={inside} wanted={item} />}
        </p>
      )}
    </div>
  );
}

function Inside({ inside, wanted }: { inside: BasketItem; wanted: BasketItem }) {
  return (
    <>
      {inside.servings === null
        ? t('basket.inside')
        : t('basket.inside.for', { servings: inside.servings })}{' '}
      {inside.servings !== wanted.servings && `${t('basket.again')} `}
      <Link to="/basket">{t('basket.see')}</Link>
    </>
  );
}

/** A market basket. */
export function BasketDrawing({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 100 100" className={className} aria-hidden="true" focusable="false">
      <path d="M24 46C24 6 76 6 76 46" fill="none" />
      <path d="M8 46h84l-10 40c-1 4-3 5-6 5H24c-3 0-5-1-6-5z" fill="var(--paint-toast)" />
      <path d="M14 62h72M18 77h64M36 46l5 44M64 46l-5 44" fill="none" />
    </svg>
  );
}
