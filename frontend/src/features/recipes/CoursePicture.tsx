import type { ReactNode } from 'react';

import { FOODS, type Food } from '@/features/pictures/foods';
import { FoodPicture } from '@/features/pictures/FoodPicture';
import pictures from '@/features/pictures/pictures.module.css';

import type { Course } from './filters';

type Kind = Course | 'all';

/** The kinds that a single food shows well. */
const BY_FOOD: Partial<Record<Kind, Food>> = {
  breakfast: 'egg',
  starter: 'shrimp',
  side: 'greens',
  bread: 'bread',
} satisfies Partial<Record<Kind, keyof typeof FOODS>>;

const DRAWINGS: Partial<Record<Kind, ReactNode>> = {
  all: (
    <>
      <path d="M30 12v24c0 8-12 8-12 0V12M24 12v76" fill="none" />
      <circle cx="56" cy="50" r="24" fill="var(--paint-lemon)" />
      <path d="M90 88V12c-8 6-10 22-8 38h8" fill="none" />
    </>
  ),
  soup: (
    <>
      <path d="M36 34c-6-8 6-10 0-20M52 34c-6-8 6-10 0-20M68 34c-6-8 6-10 0-20" fill="none" />
      <path d="M10 46h80c0 26-16 42-40 42S10 72 10 46z" fill="var(--paint-tomato)" />
      <path d="M10 46h80" />
    </>
  ),
  main: (
    <>
      <circle cx="50" cy="52" r="38" fill="var(--paint-white)" />
      <path
        d="M30 58c2-20 30-26 40-8 4 14-10 22-22 20-10 0-18-4-18-12z"
        fill="var(--paint-toast)"
      />
      <path d="M36 38c-8 0-10-6-10-10 8 0 10 4 10 10z" fill="var(--paint-leaf)" />
    </>
  ),
  dessert: (
    <>
      <path d="M12 54l62-26c8 6 14 14 14 26z" fill="var(--paint-rose)" />
      <path d="M12 54h76v28H12z" fill="var(--paint-cream)" />
      <path d="M12 68h76" />
      <circle cx="66" cy="22" r="8" fill="var(--paint-tomato)" />
    </>
  ),
  sauce: (
    <>
      <path d="M26 34h48v46c0 6-4 10-10 10H36c-6 0-10-4-10-10z" fill="var(--paint-tomato)" />
      <path d="M22 16h56v18H22z" fill="var(--paint-toast)" />
      <path d="M36 52h28v18H36z" fill="var(--paint-white)" />
    </>
  ),
  drink: (
    <>
      <path d="M58 40L70 8h12" fill="none" />
      <path d="M22 28h56l-8 62H30z" fill="var(--paint-white)" />
      <path d="M25 48h50l-5 42H30z" fill="var(--paint-orange)" />
    </>
  ),
};

/** A small drawing of a kind of dish. Its name is written beside it. */
export function CoursePicture({ kind }: { kind: Kind }) {
  const food = BY_FOOD[kind];
  if (food) return <FoodPicture food={food} />;
  return (
    <svg viewBox="0 0 100 100" className={pictures.picture} aria-hidden="true" focusable="false">
      {DRAWINGS[kind]}
    </svg>
  );
}
