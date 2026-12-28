import '@testing-library/jest-dom/vitest';

import { cleanup } from '@testing-library/react';
import { afterAll, afterEach, beforeAll, vi } from 'vitest';

import { server } from './server';

// A request that no test has planned is a mistake, not something to ignore.
beforeAll(() => {
  // The simulated browser cannot scroll, and says so each time.
  vi.spyOn(window, 'scrollTo').mockImplementation(() => undefined);
  server.listen({ onUnhandledFrame: 'error' });
});
afterEach(() => {
  cleanup();
  server.resetHandlers();
});
afterAll(() => {
  server.close();
});
