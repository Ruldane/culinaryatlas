import { http, HttpResponse } from 'msw';

import type { Draft, DraftSave } from '@/lib/api';

import { ada, refusal, server, signedInAs } from './server';

export const draft: Draft = {
  id: 'd1',
  title: 'Lentils',
  status: 'editing',
  slug: null,
  withdrawn: false,
  updated_at: '2026-01-02T10:00:00Z',
  revision: 3,
  note: null,
  origin: 'user',
  content: {
    title: 'Lentils',
    description: 'A pot.',
    servings: 4,
    prep_minutes: 10,
    cook_minutes: 30,
    total_minutes: null,
    difficulty: 'easy',
    course: 'main',
    countries: ['MA'],
    terms: [],
    ingredients: [
      { quantity: '200', unit: 'g', name: 'lentils', note: '', section: '' },
      { quantity: '2', unit: null, name: 'carrots', note: '', section: '' },
    ],
    steps: [
      { instruction: 'Rinse.', duration_seconds: null },
      { instruction: 'Simmer.', duration_seconds: 1800 },
    ],
    photo: null,
  },
};

/** A small studio that keeps what it receives. */
export function openStudio(start: Draft = draft) {
  const saves: DraftSave[] = [];
  let current = start;
  signedInAs(ada);
  server.use(
    http.get('*/api/v1/studio/recipes', () => HttpResponse.json({ items: [current] })),
    http.get('*/api/v1/studio/recipes/d1', () => HttpResponse.json(current)),
    http.patch('*/api/v1/studio/recipes/d1', async ({ request }) => {
      const save = (await request.json()) as DraftSave;
      if (save.revision !== current.revision) return refusal(409, 'draft_changed');
      saves.push(save);
      current = { ...current, revision: current.revision + 1, content: save.content };
      return HttpResponse.json(current);
    }),
    http.post('*/api/v1/studio/recipes/d1/submit', () => {
      current = { ...current, status: 'submitted' };
      return HttpResponse.json(current);
    }),
    http.post('*/api/v1/studio/recipes/d1/withdraw', () => {
      current = { ...current, status: 'editing' };
      return HttpResponse.json(current);
    }),
  );
  return saves;
}
