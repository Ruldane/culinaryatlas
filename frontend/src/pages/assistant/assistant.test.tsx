import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { beforeEach, expect, test } from 'vitest';

import type { Run, RunAnswer, RunRequest } from '@/lib/api';
import { tagine, tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const THREAD = '0198c0de-0000-7000-8000-000000000001';

const FOUND: RunAnswer = {
  kind: 'recipes',
  written_by: 'ai',
  fallback: null,
  message: 'A tagine keeps you warm.',
  enough: true,
  recipes: [{ recipe: tagineSummary, why: 'It simmers for an hour.' }],
  recipe: null,
  changes: [],
  notes: [],
  ingredients: [],
  left_out_groups: ['milk'],
  left_out_foods: [],
  max_minutes: null,
};

function run(changes: Partial<Run> = {}): Run {
  return {
    id: '0198c0de-0000-7000-8000-00000000000a',
    thread_id: THREAD,
    kind: 'ask',
    question: 'something warm',
    status: 'succeeded',
    stage: null,
    error: null,
    created_at: '2026-12-28T10:00:00Z',
    answer: FOUND,
    saved_recipe_id: null,
    ...changes,
  };
}

function show(...runs: Run[]) {
  server.use(
    http.get('*/api/v1/assistant/threads/:id', () =>
      HttpResponse.json({ id: THREAD, title: 'warm', updated_at: '2026-12-28T10:00:00Z', runs }),
    ),
  );
  renderApp(`/assistant/${THREAD}`);
}

function threads(writes = true) {
  const items = [{ id: THREAD, title: 'warm', updated_at: '2026-12-28T10:00:00Z' }];
  server.use(http.get('*/api/v1/assistant/threads', () => HttpResponse.json({ items, writes })));
}

beforeEach(() => {
  signedInAs(ada);
  threads();
  server.use(
    http.get('*/api/v1/me/preferences', () =>
      HttpResponse.json({
        household_size: null,
        excluded_groups: [],
        excluded_foods: [],
        appliances: [],
      }),
    ),
    http.get('*/api/v1/recipes/:slug', () => HttpResponse.json(tagine)),
  );
});

test('a question becomes a conversation, and its answer cites recipes', async () => {
  const sent: { body: RunRequest; key: string | null }[] = [];
  let polls = 0;
  server.use(
    http.post('*/api/v1/assistant/runs', async ({ request }) => {
      const body = (await request.json()) as RunRequest;
      sent.push({ body, key: request.headers.get('idempotency-key') });
      return HttpResponse.json(run({ status: 'queued', answer: null }), { status: 202 });
    }),
    http.get('*/api/v1/assistant/threads/:id', () => {
      polls += 1;
      const runs = [polls > 1 ? run() : run({ status: 'running', stage: 'writing', answer: null })];
      return HttpResponse.json({ id: THREAD, title: 'warm', updated_at: '2026-12-28', runs });
    }),
  );
  renderApp('/assistant');

  await userEvent.type(
    await screen.findByLabelText('What would you like to cook?'),
    'something warm',
  );
  await userEvent.click(screen.getByRole('button', { name: 'Ask' }));

  expect(await screen.findByText(/Writing. This can take a minute/)).toBeInTheDocument();
  expect(
    await screen.findByText('It simmers for an hour.', {}, { timeout: 4000 }),
  ).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Chicken tagine' })).toBeInTheDocument();
  expect(screen.getByText(/Left out: milk/)).toBeInTheDocument();
  expect(screen.getByText(/Written by an AI from the recipes shown/)).toBeInTheDocument();
  expect(sent).toHaveLength(1);
  expect(sent[0]?.body).toEqual({ question: 'something warm' });
  expect(sent[0]?.key).toMatch(/^[0-9a-f-]{36}$/);
});

test('the same words sent again keep their key', async () => {
  const keys: (string | null)[] = [];
  server.use(
    http.post('*/api/v1/assistant/runs', ({ request }) => {
      keys.push(request.headers.get('idempotency-key'));
      return refusal(409, 'assistant_busy');
    }),
  );
  renderApp('/assistant');

  const question = await screen.findByLabelText('What would you like to cook?');
  await userEvent.type(question, 'soup');
  await userEvent.click(screen.getByRole('button', { name: 'Ask' }));
  expect(await screen.findByRole('alert')).toHaveTextContent('Wait for the current answer');
  await userEvent.click(screen.getByRole('button', { name: 'Ask' }));
  await waitFor(() => {
    expect(keys).toHaveLength(2);
  });
  await userEvent.type(question, 's');
  await userEvent.click(screen.getByRole('button', { name: 'Ask' }));
  await waitFor(() => {
    expect(keys).toHaveLength(3);
  });

  expect(keys[0]).toBe(keys[1]);
  expect(keys[2]).not.toBe(keys[0]);
});

test('an answer of the search alone says that no AI wrote it', async () => {
  show(
    run({
      answer: { ...FOUND, written_by: 'site', fallback: 'model_off', message: '', enough: false },
    }),
  );

  expect(await screen.findByText(/No AI wrote this answer/)).toBeInTheDocument();
  expect(screen.getByText(/They may not be what you asked/)).toBeInTheDocument();
  expect(screen.queryByText(/Written by an AI/)).not.toBeInTheDocument();
});

test('a failure and an unknown reason are both explained', async () => {
  show(
    run({ status: 'failed', error: 'model_unavailable', answer: null }),
    run({ id: 'b', question: 'again', status: 'failed', error: 'new_code', answer: null }),
  );

  const alerts = await screen.findAllByRole('alert');
  expect(alerts[0]).toHaveTextContent('The AI does not answer now');
  expect(alerts[1]).toHaveTextContent('Something stopped this request');
});

test('a written recipe is marked, warns, and can be saved', async () => {
  let saves = 0;
  server.use(
    http.post('*/api/v1/assistant/runs/:id/save', () => {
      saves += 1;
      return HttpResponse.json({ recipe_id: 'new-draft' });
    }),
  );
  const recipe = {
    ...tagine,
    origin: 'ai' as const,
    adapted_from: { slug: 'chicken-tagine', title: 'Chicken tagine' },
  };
  const answer: RunAnswer = {
    ...FOUND,
    kind: 'recipe',
    recipes: [],
    recipe,
    changes: ['Less salt, as you asked.'],
    notes: ['poultry', 'allergens'],
  };
  show(run({ kind: 'adapt', answer }));

  const page = within(await screen.findByRole('article'));
  expect(page.getByText(/Nobody has tested it/)).toBeInTheDocument();
  expect(page.getByRole('link', { name: 'Chicken tagine' })).toBeInTheDocument();
  expect(page.getByText('Less salt, as you asked.')).toBeInTheDocument();
  expect(screen.getByRole('complementary', { name: 'Good to know' })).toHaveTextContent('74 °C');

  await userEvent.click(page.getByRole('button', { name: 'Save in my studio' }));
  expect(await page.findByRole('link', { name: 'Open the draft' })).toHaveAttribute(
    'href',
    '/studio/new-draft',
  );
  expect(saves).toBe(1);
});

test('a recipe is adapted for a machine and a number of people', async () => {
  const sent: RunRequest[] = [];
  server.use(
    http.post('*/api/v1/assistant/runs', async ({ request }) => {
      sent.push((await request.json()) as RunRequest);
      return HttpResponse.json(run(), { status: 202 });
    }),
    http.get('*/api/v1/assistant/threads/:id', () =>
      HttpResponse.json({ id: THREAD, title: 'x', updated_at: '2026-12-28', runs: [run()] }),
    ),
  );
  renderApp('/assistant?recipe=chicken-tagine');

  await userEvent.type(await screen.findByLabelText('What should change?'), 'no garlic');
  await userEvent.selectOptions(screen.getByLabelText('For how many people'), '2');
  await userEvent.selectOptions(screen.getByLabelText('Cook it with'), 'Air fryer');
  await userEvent.click(screen.getByRole('button', { name: 'Adapt this recipe' }));

  expect(await screen.findByRole('heading', { name: 'something warm' })).toBeInTheDocument();
  expect(sent).toEqual([
    { question: 'no garlic', recipe: 'chicken-tagine', servings: 2, appliance: 'air_fryer' },
  ]);
});

test('without a model, a recipe cannot be adapted and the page says so', async () => {
  threads(false);
  renderApp('/assistant?recipe=chicken-tagine');

  expect(await screen.findByText(/writes recipes is not open to you/)).toBeInTheDocument();
  expect(screen.queryByLabelText('What should change?')).not.toBeInTheDocument();
});

test('a request can be stopped, and a conversation deleted', async () => {
  const calls: string[] = [];
  server.use(
    http.post('*/api/v1/assistant/runs/:id/cancel', () => {
      calls.push('cancel');
      return HttpResponse.json(run({ status: 'canceled', answer: null }));
    }),
    http.delete('*/api/v1/assistant/threads/:id', () => {
      calls.push('delete');
      return new HttpResponse(null, { status: 204 });
    }),
  );
  show(run({ status: 'queued', answer: null }));

  await userEvent.click(await screen.findByRole('button', { name: 'Stop' }));
  await userEvent.click(screen.getByRole('button', { name: 'Delete this conversation' }));
  await userEvent.click(screen.getByRole('button', { name: 'Delete it' }));

  expect(await screen.findByLabelText('What would you like to cook?')).toBeInTheDocument();
  expect(calls).toEqual(['cancel', 'delete']);
});

test('someone else’s conversation looks absent', async () => {
  server.use(http.get('*/api/v1/assistant/threads/:id', () => refusal(404, 'not_found')));
  renderApp(`/assistant/${THREAD}`);

  expect(
    await screen.findByRole('heading', { name: 'This conversation is not here' }),
  ).toBeInTheDocument();
});
