import { http, HttpResponse } from 'msw';
import { setupServer } from 'msw/node';

export const readyReport = { ready: true, checks: { database: 'ok', queue: 'ok' } };

export const server = setupServer(http.get('*/ready', () => HttpResponse.json(readyReport)));
