/** What this device keeps for later. The work is done by public/sw.js. */
const KEPT = 'kept-1';
const RECIPE = /^\/api\/v1\/recipes\/([a-z0-9-]+)$/;

export interface KeptRecipe {
  slug: string;
  title: string;
}

/** Older browsers, and pages without a secure address, keep nothing. */
export function canKeep(): boolean {
  return 'serviceWorker' in navigator && 'caches' in window;
}

export async function startPocket(): Promise<void> {
  if (!canKeep()) return;
  try {
    await navigator.serviceWorker.register('/sw.js');
    const { active } = await navigator.serviceWorker.ready;
    const files = performance
      .getEntriesByType('resource')
      .map(({ name }) => new URL(name))
      .filter(({ origin, pathname }) => origin === location.origin && !pathname.startsWith('/api/'))
      .map(({ pathname, search }) => pathname + search);
    active?.postMessage({ type: 'files', files: [...new Set(files)] });
  } catch {
    // The site works as before, with the network only.
  }
}

/** Leave nothing of the person on this device. */
export function forgetKept(): void {
  if (canKeep()) navigator.serviceWorker.controller?.postMessage({ type: 'forget' });
}

/** The recipes that open without network, the last read first. */
export async function listKept(): Promise<KeptRecipe[]> {
  if (!canKeep()) return [];
  const cache = await caches.open(KEPT);
  const found: KeptRecipe[] = [];
  for (const request of await cache.keys()) {
    const slug = RECIPE.exec(new URL(request.url).pathname)?.[1];
    const answer = slug && (await cache.match(request));
    if (!answer) continue;
    const { title } = (await answer.json()) as { title?: string };
    if (title) found.push({ slug, title });
  }
  return found.reverse();
}
