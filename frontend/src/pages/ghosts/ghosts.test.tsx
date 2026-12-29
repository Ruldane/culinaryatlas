import { screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { expect, test } from 'vitest';

import type { GhostView } from '@/lib/api';
import { tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, server, signedInAs } from '@/test/server';

const ghost: GhostView = {
  id: 'g1',
  status: 'open',
  contains: ['milk'],
  clues: [{ kind: 'ingredient', text: 'salt' }],
  clues_left: 1,
  guesses: 0,
  recipe: null,
};
const PATH = '*/api/v1/me/ghost';

const show = (waiting: GhostView | null) => {
  signedInAs(ada);
  server.use(http.get(PATH, () => HttpResponse.json({ ghost: waiting, found: 2, escaped: 1 })));
};

test('a ghost comes, warns of what it holds, and gives a clue', async () => {
  show(null);
  server.use(http.post(PATH, () => HttpResponse.json(ghost, { status: 201 })));
  renderApp('/ghost');

  await userEvent.click(await screen.findByRole('button', { name: 'Call a ghost' }));

  expect(await screen.findByText(/Contains milk/)).toBeInTheDocument();
  const clues = screen.getByRole('list', { name: 'What the ghost says' });
  expect(within(clues).getAllByRole('listitem')).toHaveLength(1);
  expect(screen.getByText('Named: 2. Escaped: 1.')).toBeInTheDocument();
});

test('another clue appears, then the ghost is silent', async () => {
  show(ghost);
  server.use(
    http.post(`${PATH}/clue`, () =>
      HttpResponse.json({
        ...ghost,
        clues: [...ghost.clues, { kind: 'country', text: 'Morocco' }],
        clues_left: 0,
      }),
    ),
  );
  renderApp('/ghost');

  await userEvent.click(await screen.findByRole('button', { name: 'One more clue (1 left)' }));

  expect(await screen.findByText('Morocco')).toBeInTheDocument();
  expect(screen.getByText('The ghost has said everything.')).toBeInTheDocument();
});

test('a name is close, then right', async () => {
  show(ghost);
  server.use(
    http.post(`${PATH}/guess`, async ({ request }) => {
      const { title } = (await request.json()) as { title: string };
      return HttpResponse.json(
        title === 'Tagine'
          ? { answer: 'close', ghost: { ...ghost, guesses: 1 } }
          : { answer: 'found', ghost: { ...ghost, status: 'found', recipe: tagineSummary } },
      );
    }),
  );
  renderApp('/ghost');

  const field = await screen.findByLabelText('What is its name?');
  await userEvent.type(field, 'Tagine');
  await userEvent.click(screen.getByRole('button', { name: 'Say the name' }));
  expect(await screen.findByText(/The ghost shivers/)).toBeInTheDocument();

  await userEvent.clear(screen.getByLabelText('What is its name?'));
  await userEvent.type(screen.getByLabelText('What is its name?'), 'Chicken tagine');
  await userEvent.click(screen.getByRole('button', { name: 'Say the name' }));

  expect(await screen.findByText('You named it: Chicken tagine')).toBeInTheDocument();
  expect(screen.getByRole('button', { name: 'Call another ghost' })).toBeInTheDocument();
});
