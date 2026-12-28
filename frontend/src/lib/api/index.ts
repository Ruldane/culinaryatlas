/** The only way to the backend. Features import from here, never from ./generated. */
import { client } from './generated/client.gen';

// The API shares the origin of the page, in development as in production.
client.setConfig({ baseUrl: window.location.origin });

let csrfToken: string | null = null;

/** Keep the token of the session. Every change must carry it. */
export function setCsrfToken(token: string | null) {
  csrfToken = token;
}

client.interceptors.request.use((request) => {
  if (csrfToken && request.method !== 'GET') request.headers.set('X-CSRF-Token', csrfToken);
  return request;
});

export { ApiFailure, dataOf } from './result';
export * from './generated/sdk.gen';
export type * from './generated/types.gen';
