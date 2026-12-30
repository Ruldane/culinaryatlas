import { Link, useLocation } from 'react-router';

import { placeAt } from '@/features/kitchen/map';
import { t } from '@/i18n';

import { PlaceDrawing, type PlaceName } from './PlaceDrawing';
import styles from './PlaceLinks.module.css';

const PLACES = [
  ['/recipes', 'recipes', t('nav.recipes')],
  ['/atlas', 'atlas', t('nav.atlas')],
  ['/kitchen', 'kitchen', t('nav.kitchen')],
  ['/wonders', 'wonders', t('nav.wonders')],
  ['/assistant', 'assistant', t('nav.assistant')],
] as const satisfies readonly (readonly [string, PlaceName, string])[];

/** The place that holds an address: a tool belongs to the kitchen, and a wonder to the wonders. */
function holderOf(pathname: string): string | undefined {
  const direct = PLACES.find(([path]) => pathname === path || pathname.startsWith(`${path}/`));
  if (direct) return direct[0];
  const place = placeAt(pathname);
  if (!place) return undefined;
  return place.tone === 'wonders' ? '/wonders' : '/kitchen';
}

/** The five places of the site. At the top of a screen, and under the thumb on a phone. */
export function PlaceLinks() {
  const { pathname } = useLocation();
  const holder = holderOf(pathname);
  return (
    <nav aria-label={t('nav.label')} className={styles.places}>
      {PLACES.map(([path, name, label]) => (
        <Link key={path} to={path} aria-current={path === holder ? 'page' : undefined}>
          <PlaceDrawing place={name} className={styles.drawing} />
          <span>{label}</span>
        </Link>
      ))}
    </nav>
  );
}
