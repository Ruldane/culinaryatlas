import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { afterEach, beforeEach, expect, test, vi } from 'vitest';

import type { CapsuleItem } from '@/lib/api';
import { addDays, today } from '@/i18n/days';
import { tagineSummary } from '@/test/recipes';
import { renderApp } from '@/test/render';
import { ada, refusal, server, signedInAs } from '@/test/server';

const capsule: CapsuleItem = {
  id: 'c1',
  to: 'Rose',
  sender: 'Ada',
  opens_on: addDays(today(), 10),
  sealed_at: '2026-12-29T18:00:00Z',
  open: false,
  has_voice: false,
  words: null,
  recipe: null,
};

/** A microphone that hears four bytes. */
class FakeRecorder {
  state = 'inactive';
  mimeType = 'audio/webm';
  ondataavailable?: (event: { data: Blob }) => void;
  onstop?: () => void;
  start() {
    this.state = 'recording';
  }
  stop() {
    this.state = 'inactive';
    this.ondataavailable?.({ data: new Blob(['wave']) });
    this.onstop?.();
  }
}

const track = { stop: vi.fn() };

beforeEach(() => {
  vi.stubGlobal('MediaRecorder', FakeRecorder);
  Object.defineProperty(navigator, 'mediaDevices', {
    configurable: true,
    value: { getUserMedia: () => Promise.resolve({ getTracks: () => [track] }) },
  });
  URL.createObjectURL = () => 'blob:voice';
  URL.revokeObjectURL = () => undefined;
});

afterEach(() => {
  vi.unstubAllGlobals();
  Reflect.deleteProperty(navigator, 'mediaDevices');
  track.stop.mockClear();
});

test('a person closes words and a voice in a jar', async () => {
  signedInAs(ada);
  const asked: unknown[] = [];
  let heard = 0;
  server.use(
    http.get('*/api/v1/me/capsules', () => HttpResponse.json({ items: [] })),
    http.post('*/api/v1/me/capsules', async ({ request }) => {
      asked.push(await request.json());
      return HttpResponse.json({ capsule, secret: 's3cret' }, { status: 201 });
    }),
    http.put('*/api/v1/me/capsules/c1/voice', () => {
      heard += 1;
      return HttpResponse.json({ ...capsule, has_voice: true });
    }),
  );
  renderApp('/capsules');

  await userEvent.type(await screen.findByLabelText('For whom? A first name'), 'Rose');
  await userEvent.type(screen.getByLabelText('Your words for that day'), 'Add the lemon last.');
  await userEvent.click(screen.getByRole('button', { name: 'Record your voice' }));
  await userEvent.click(await screen.findByRole('button', { name: 'Stop' }));
  expect(await screen.findByLabelText('Your recording')).toBeInTheDocument();
  expect(track.stop).toHaveBeenCalled();
  await userEvent.click(screen.getByRole('button', { name: 'Close the capsule' }));

  expect(await screen.findByText(/\/capsule#token=s3cret$/)).toBeInTheDocument();
  await waitFor(() => {
    expect(heard).toBe(1);
  });
  expect(asked).toEqual([
    {
      to: 'Rose',
      words: 'Add the lemon last.',
      opens_on: addDays(today(), 365),
      slug: null,
    },
  ]);
});

test('a refused microphone is explained', async () => {
  signedInAs(ada);
  Object.defineProperty(navigator, 'mediaDevices', {
    configurable: true,
    value: { getUserMedia: () => Promise.reject(new Error('denied')) },
  });
  server.use(http.get('*/api/v1/me/capsules', () => HttpResponse.json({ items: [] })));
  renderApp('/capsules');

  await userEvent.click(await screen.findByRole('button', { name: 'Record your voice' }));

  expect(await screen.findByText(/did not give the microphone/)).toBeInTheDocument();
});

test('the author waits too', async () => {
  signedInAs(ada);
  server.use(http.get('*/api/v1/me/capsules', () => HttpResponse.json({ items: [capsule] })));
  renderApp('/capsules');

  const jar = await screen.findByRole('article', { name: 'For Rose' });
  expect(within(jar).getByText(/^Opens on /)).toBeInTheDocument();
  expect(within(jar).queryByRole('blockquote')).not.toBeInTheDocument();
});

test('before its day, a link only counts the days', async () => {
  server.use(
    http.get('*/api/v1/capsules/held', ({ request }) => {
      expect(request.headers.get('X-Link-Secret')).toBe('s3cret');
      return HttpResponse.json(capsule);
    }),
  );
  renderApp('/capsule#token=s3cret');

  expect(await screen.findByText('Days left: 10')).toBeInTheDocument();
});

test('on its day, the words, the voice and the dish come out', async () => {
  const opened = {
    ...capsule,
    open: true,
    has_voice: true,
    words: 'Add the lemon last.',
    recipe: tagineSummary,
  };
  server.use(
    http.get('*/api/v1/capsules/held', () => HttpResponse.json(opened)),
    http.get('*/api/v1/capsules/held/voice', () =>
      HttpResponse.arrayBuffer(new ArrayBuffer(4), { headers: { 'Content-Type': 'audio/webm' } }),
    ),
  );
  renderApp('/capsule#token=s3cret');

  expect(await screen.findByText('Add the lemon last.')).toBeInTheDocument();
  expect(screen.getByRole('link', { name: 'Chicken tagine' })).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'Hear Ada' }));
  expect(await screen.findByLabelText('The voice of Ada')).toBeInTheDocument();
});

test('an old link leads nowhere', async () => {
  server.use(http.get('*/api/v1/capsules/held', () => refusal(404, 'not_found')));
  renderApp('/capsule#token=old');

  expect(await screen.findByText('No capsule behind this link')).toBeInTheDocument();
});
