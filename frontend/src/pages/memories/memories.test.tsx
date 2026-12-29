import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { MemoryRound } from '@/lib/api';
import { tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

const MEMORY = 'My aunt lifted a clay lid and it smelled of lemon.';

const first: MemoryRound = {
  id: 'r1',
  status: 'queued',
  error: null,
  round: 1,
  memory: MEMORY,
  clues: [],
  answer: null,
};
const lead = {
  name: 'Tajine',
  country: 'MA',
  why: 'The clay lid and the lemon.',
  confidence: 'possible' as const,
  recipe: null,
};
const asking = {
  message: 'I see a clay pot.',
  questions: ['With bread?', 'Any olives?'],
  guesses: [lead],
};

test('a memory becomes questions, then a dish of the atlas', async () => {
  signedInAs(ada);
  const answers: unknown[] = [];
  const second: MemoryRound = {
    ...first,
    id: 'r2',
    round: 2,
    clues: [{ question: 'With bread?', answer: 'Yes, always' }],
  };
  server.use(
    http.post('*/api/v1/assistant/memories', () => HttpResponse.json(first, { status: 202 })),
    http.get('*/api/v1/assistant/memories/r1', () =>
      HttpResponse.json({ ...first, status: 'succeeded', answer: asking }),
    ),
    http.post('*/api/v1/assistant/memories/r1/answers', async ({ request }) => {
      answers.push(await request.json());
      return HttpResponse.json(second, { status: 202 });
    }),
    http.get('*/api/v1/assistant/memories/r2', () =>
      HttpResponse.json({
        ...second,
        status: 'succeeded',
        answer: {
          message: 'I think we have it.',
          questions: [],
          guesses: [{ ...lead, confidence: 'strong', recipe: tagineSummary }],
        },
      }),
    ),
  );
  renderApp('/lost-dish');

  await userEvent.type(await screen.findByLabelText('What do you remember?'), MEMORY);
  await userEvent.click(screen.getByRole('button', { name: 'Open the case' }));

  expect(await screen.findByText('A possible lead')).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Look for it in the atlas' })).toBeInTheDocument();
  await userEvent.type(screen.getByLabelText('With bread?'), 'Yes, always');
  await userEvent.click(screen.getByRole('button', { name: 'Give the answers' }));

  expect(await screen.findByText('A strong lead')).toBeInTheDocument();
  expect(answers).toEqual([{ answers: ['Yes, always', ''] }]);
  expect(screen.getByRole('link', { name: 'Open its recipe' })).toHaveAttribute(
    'href',
    '/recipes/chicken-tagine',
  );
  expect(screen.queryByRole('button', { name: 'Give the answers' })).not.toBeInTheDocument();
});

test('a round that fails says why, and the search can start again', async () => {
  signedInAs(ada);
  server.use(
    http.post('*/api/v1/assistant/memories', () => HttpResponse.json(first, { status: 202 })),
    http.get('*/api/v1/assistant/memories/r1', () =>
      HttpResponse.json({ ...first, status: 'failed', error: 'no_lead' }),
    ),
  );
  renderApp('/lost-dish');

  await userEvent.type(await screen.findByLabelText('What do you remember?'), MEMORY);
  await userEvent.click(screen.getByRole('button', { name: 'Open the case' }));

  expect(await screen.findByText(/found no lead/)).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Tell another memory' }));
  expect(screen.getByLabelText('What do you remember?')).toBeInTheDocument();
});
