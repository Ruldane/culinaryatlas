import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { type ComponentProps, useState } from 'react';
import { RouterProvider } from 'react-router';

interface AppProps {
  router: ComponentProps<typeof RouterProvider>['router'];
}

/** Providers of the whole application. The router is given, so tests can choose the address. */
export function App({ router }: AppProps) {
  const [queryClient] = useState(() => new QueryClient());
  return (
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  );
}
