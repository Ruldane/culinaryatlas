import { useState } from 'react';
import { useSearchParams } from 'react-router';

import type { PickedRecipe } from './RecipePicker';
import { useRecipe } from './useRecipe';

/** The dish of a form. A link such as `?recipe=ratatouille` chooses it in advance. */
export function usePickedRecipe() {
  const [address] = useSearchParams();
  const wanted = address.get('recipe') ?? '';
  const { data } = useRecipe(wanted, wanted !== '');
  // Undefined: the person has not touched it, so the address still decides.
  const [picked, pick] = useState<PickedRecipe | null>();
  return [picked === undefined ? (data ?? null) : picked, pick] as const;
}
