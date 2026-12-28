import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useNavigate } from 'react-router';

import { dataOf, type Draft, getDraft, startRecipe } from '@/lib/api';

export const draftKey = (id: string) => ['draft', id];

export function useDraft(id: string) {
  return useQuery({
    queryKey: draftKey(id),
    queryFn: ({ signal }) => dataOf(getDraft({ path: { recipe_id: id }, signal })),
    // The page owns the words from now on. A silent refresh would replace them.
    staleTime: Infinity,
    gcTime: 0,
  });
}

/** Start a recipe, or open the draft of a published one, and go to the editor. */
export function useStartRecipe() {
  const queries = useQueryClient();
  const navigate = useNavigate();
  return useMutation({
    mutationFn: (slug?: string) => dataOf(startRecipe({ body: { slug } })),
    onSuccess: (draft: Draft) => {
      queries.setQueryData(draftKey(draft.id), draft);
      void queries.invalidateQueries({ queryKey: ['own-recipes'] });
      return navigate(`/studio/${draft.id}`);
    },
  });
}
