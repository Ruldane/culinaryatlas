import { useQuery } from '@tanstack/react-query';

import { getReadiness } from '@/lib/api';

export type ServiceState = 'checking' | 'ready' | 'degraded' | 'unreachable';

const REFRESH_MS = 30_000;

async function fetchState(signal: AbortSignal): Promise<ServiceState> {
  const { data, response } = await getReadiness({ signal });
  if (data?.ready) return 'ready';
  // 503 is the documented answer of an API that runs without one of its dependencies.
  return response?.status === 503 ? 'degraded' : 'unreachable';
}

/** Follow the state of the backend while the page is visible. */
export function useServiceStatus(): ServiceState {
  const { data, isError } = useQuery({
    queryKey: ['service-status'],
    queryFn: ({ signal }) => fetchState(signal),
    refetchInterval: REFRESH_MS,
    retry: false,
  });
  return isError ? 'unreachable' : (data ?? 'checking');
}
