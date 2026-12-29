import { useQuery } from '@tanstack/react-query';

import { language } from '@/i18n';
import { dataOf, type Gesture, listGestures } from '@/lib/api';

type Language = 'en' | 'fr';

const NONE: readonly Gesture[] = [];
const isKnown = (lang: string): lang is Language => lang === 'en' || lang === 'fr';

/** The gestures in one language. They only change with the site itself. */
export function useGestures(lang: string = language): readonly Gesture[] {
  const { data } = useQuery({
    queryKey: ['gestures', lang],
    queryFn: ({ signal }) =>
      dataOf(listGestures({ query: { language: isKnown(lang) ? lang : 'en' }, signal })),
    enabled: isKnown(lang),
    staleTime: Infinity,
  });
  return data?.items ?? NONE;
}
