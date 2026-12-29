import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { type ComponentProps, useState } from 'react';
import { RouterProvider } from 'react-router';

import { ApiFailure } from '@/lib/api';

interface AppProps {
  router: ComponentProps<typeof RouterProvider>['router'];
}

/** Ask again after an incident, but not after a refusal: the answer would be the same. */
function retry(count: number, error: Error): boolean {
  const refused = error instanceof ApiFailure && error.status >= 400 && error.status < 500;
  return !refused && count < 2;
}

const retryDelay = (count: number) => 500 * 2 ** count;

/** Providers of the whole application. The router is given, so tests can choose the address. */
export function App({ router }: AppProps) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          // Always asked: without network, public/sw.js answers with what this device kept.
          queries: { retry, retryDelay, networkMode: 'always', refetchOnReconnect: true },
          mutations: { networkMode: 'always' },
        },
      }),
  );
  return (
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  );
}
