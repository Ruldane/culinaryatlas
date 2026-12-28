import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';

import { hasOtherMeasures, toMetric } from '@/features/recipes/measures';
import { type Language, language } from '@/i18n';
import {
  dataOf,
  getTranslation,
  type RecipeDetail,
  requestTranslation,
  type TranslatedRecipe,
} from '@/lib/api';
import { readStored, store } from '@/lib/stored';

/** The language of the recipes. Their translations are written by a model. */
const WRITTEN_IN: Language = 'en';

/** Put the translated words in the recipe. Quantities, units and times stay the original ones. */
export function mergeTranslation(recipe: RecipeDetail, words: TranslatedRecipe): RecipeDetail {
  return {
    ...recipe,
    title: words.title,
    description: words.description,
    ingredients: recipe.ingredients.map((line, index) => {
      const { name, note, section } = words.ingredients[index] ?? { ...line };
      return { ...line, name: name, text: name, note: note ?? null, section: section ?? null };
    }),
    steps: recipe.steps.map((step, index) => ({
      ...step,
      instruction: words.steps[index] ?? step.instruction,
    })),
  };
}

function useStoredFlag(name: string) {
  const [flag, setFlag] = useState(() => readStored(name) === 'yes');
  return [
    flag,
    (wanted: boolean) => {
      store(name, wanted ? 'yes' : 'no');
      setFlag(wanted);
    },
  ] as const;
}

/** How this person reads recipes: their language and their measures. Kept in the browser. */
export function useReading(original: RecipeDetail) {
  const [wantsOriginal, setWantsOriginal] = useStoredFlag('read-original');
  const [metric, setMetric] = useStoredFlag('metric');
  const { slug } = original;
  const path = { slug, language };
  const queries = useQueryClient();
  const queryKey = ['translation', slug, language];
  const { data: translation } = useQuery({
    queryKey,
    queryFn: ({ signal }) => dataOf(getTranslation({ path, signal })),
    enabled: language !== WRITTEN_IN,
    refetchInterval: ({ state }) =>
      ['queued', 'running'].includes(state.data?.status ?? '') ? 1500 : false,
  });
  const ask = useMutation({
    mutationFn: () => dataOf(requestTranslation({ path })),
    onSuccess: (answer) => {
      queries.setQueryData(queryKey, answer);
    },
  });
  const words = wantsOriginal ? null : translation?.content;
  const translated = words ? mergeTranslation(original, words) : original;
  return {
    recipe: metric ? toMetric(translated) : translated,
    textLanguage: words ? language : WRITTEN_IN,
    translation,
    ask,
    setWantsOriginal,
    measures: { offered: hasOtherMeasures(original), metric, setMetric },
  };
}

export type Reading = ReturnType<typeof useReading>;
