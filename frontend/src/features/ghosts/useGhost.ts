import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useState } from 'react';

import {
  askClue,
  dataOf,
  getGhost,
  type GhostView,
  guessGhost,
  meetGhost,
  releaseGhost,
} from '@/lib/api';

const GHOST = ['ghost'];

/** The ghost of the person. A named one stays on the page until the next comes. */
export function useGhost() {
  const queries = useQueryClient();
  const [shown, setShown] = useState<GhostView>();
  const page = useQuery({
    queryKey: GHOST,
    queryFn: ({ signal }) => dataOf(getGhost({ signal })),
  });
  const show = (ghost: GhostView) => {
    setShown(ghost);
    return queries.invalidateQueries({ queryKey: GHOST });
  };
  return {
    ghost: shown ?? page.data?.ghost ?? undefined,
    page,
    meet: useMutation({ mutationFn: () => dataOf(meetGhost()), onSuccess: show }),
    clue: useMutation({ mutationFn: () => dataOf(askClue()), onSuccess: show }),
    release: useMutation({ mutationFn: () => dataOf(releaseGhost()), onSuccess: show }),
    guess: useMutation({
      mutationFn: (title: string) => dataOf(guessGhost({ body: { title } })),
      onSuccess: ({ ghost }) => show(ghost),
    }),
  };
}
