import '@testing-library/jest-dom/vitest';

import { cleanup, configure } from '@testing-library/react';
import { afterAll, afterEach, beforeAll } from 'vitest';

import { server } from './server';

// A busy computer needs more than the default second. A test that passes does not wait longer.
configure({ asyncUtilTimeout: 5000 });

// A request that no test has planned is a mistake, not something to ignore.
beforeAll(() => {
  // The simulated browser cannot scroll, and says so each time.
  window.scrollTo = () => undefined;
  server.listen({ onUnhandledFrame: 'error' });
});
afterEach(() => {
  cleanup();
  server.resetHandlers();
});
afterAll(() => {
  server.close();
});
