import { http, HttpResponse } from 'msw';
import { setupServer } from 'msw/node';

import type { Me, SessionState } from '@/lib/api';

import { countries, page, tagineSummary } from './recipes';

export const readyReport = { ready: true, checks: { database: 'ok', queue: 'ok' } };

export const visitor: SessionState = { user: null, csrf_token: null };

export const ada: Me = {
  email: 'ada@example.com',
  handle: 'ada',
  display_name: 'Ada',
  biography: '',
  role: 'member',
  second_factor: false,
  needs_second_factor: false,
};

/** Answer as the API does when it refuses. */
export function refusal(status: number, code: string, fields?: string[], headers = {}) {
  const error = { code, message: 'text of the server', request_id: 'test', fields };
  return HttpResponse.json({ error }, { status, headers });
}

export const server = setupServer(
  http.get('*/ready', () => HttpResponse.json(readyReport)),
  http.get('*/api/v1/auth/session', () => HttpResponse.json(visitor)),
  http.get('*/api/v1/countries', () => HttpResponse.json({ items: countries })),
  http.get('*/api/v1/recipes', () => HttpResponse.json(page([tagineSummary]))),
  http.get('*/api/v1/recipes/:slug/comments', () =>
    HttpResponse.json({ items: [], next_cursor: null }),
  ),
  http.get('*/api/v1/recipes/:slug/reactions', () =>
    HttpResponse.json({ loved: 0, cooked: 0, mine: [] }),
  ),
  http.get('*/api/v1/recipes/:slug/cousins', () => HttpResponse.json({ items: [] })),
  http.get('*/api/v1/gestures', () => HttpResponse.json({ items: [] })),
  http.get('*/api/v1/me/shops', () => HttpResponse.json({ items: [], can_search: false })),
  http.get('*/api/v1/me/reminders', () => HttpResponse.json({ items: [] })),
  http.get('*/api/v1/me/home', () => HttpResponse.json({ home: null })),
  http.get('*/api/v1/me/home/votes', () => HttpResponse.json({ items: [] })),
  http.get('*/api/v1/me/dinners', () => HttpResponse.json({ items: [] })),
  http.get('*/api/v1/time', () =>
    HttpResponse.json({ first_year: 1000, last_year: 2000, countries: [] }),
  ),
  http.get('*/api/v1/countries/:code/time', () => refusal(404, 'not_found')),
  http.get('*/api/v1/recipes/:slug/time', () =>
    HttpResponse.json({ countries: [], not_known: [] }),
  ),
  http.get('*/api/v1/me/postcards', () => HttpResponse.json({ items: [] })),
  http.get('*/api/v1/me/journal', () => HttpResponse.json({ items: [], next_before: null })),
  http.get('*/api/v1/me/notifications/unread', () => HttpResponse.json({ count: 0 })),
  http.get('*/api/v1/ingredients', () =>
    HttpResponse.json({ items: [{ slug: 'lemon', name: 'Lemon' }] }),
  ),
);

export function signedInAs(user: Me) {
  server.use(
    http.get('*/api/v1/auth/session', () => HttpResponse.json({ user, csrf_token: 'csrf-1' })),
  );
}
