import { t } from '@/i18n';

import { DIFFICULTIES, type Filters, without } from './filters';

export interface Shortcut {
  label: string;
  hint?: string;
  sets: Filters;
}

interface ShortcutGroup {
  title: string;
  shortcuts: Shortcut[];
}

/** What cooks have in mind before they have a dish in mind. One choice at most for each limit. */
export function listShortcuts(): ShortcutGroup[] {
  return [
    {
      title: t('search.time'),
      shortcuts: [
        { label: t('search.quick'), hint: t('search.quick.hint'), sets: { max_time: 30 } },
        { label: t('search.hour'), hint: t('search.hour.hint'), sets: { max_time: 60 } },
        { label: t('search.slow'), hint: t('search.slow.hint'), sets: { min_time: 120 } },
      ],
    },
    {
      title: t('search.effort'),
      shortcuts: [
        { label: t('search.little'), hint: t('search.little.hint'), sets: { max_prep: 15 } },
        { label: t('search.short'), hint: t('search.short.hint'), sets: { max_ingredients: 7 } },
      ],
    },
    {
      title: t('search.difficulty'),
      shortcuts: DIFFICULTIES.map((difficulty) => ({
        label: t(`recipe.difficulty.${difficulty}`),
        sets: { difficulty },
      })),
    },
    {
      title: t('search.food'),
      shortcuts: [
        {
          label: t('search.meatless'),
          hint: t('search.meatless.hint'),
          sets: { meatless: true },
        },
      ],
    },
  ];
}

export function isChosen(filters: Filters, { sets }: Shortcut): boolean {
  return Object.entries(sets).every(([name, value]) => filters[name as keyof Filters] === value);
}

/** Choose a shortcut, or let go of it when it was chosen already. */
export function toggle(filters: Filters, shortcut: Shortcut): Filters {
  const names = Object.keys(shortcut.sets) as (keyof Filters)[];
  // Quick and slow at the same time would find nothing.
  const timed = names.some((name) => name === 'max_time' || name === 'min_time');
  const rest = without(filters, ...names, ...(timed ? (['max_time', 'min_time'] as const) : []));
  return isChosen(filters, shortcut) ? rest : { ...rest, ...shortcut.sets };
}
