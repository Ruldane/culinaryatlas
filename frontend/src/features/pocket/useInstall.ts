import { useSyncExternalStore } from 'react';

/** Chrome, Edge and Samsung give this event. Safari and Firefox do not. */
interface InstallPrompt extends Event {
  prompt: () => Promise<unknown>;
}

let offer: InstallPrompt | null = null;
const listeners = new Set<() => void>();

function set(next: InstallPrompt | null) {
  offer = next;
  for (const listener of listeners) listener();
}

/** Called once, before the first page: the browser makes its offer early. */
export function listenForInstall() {
  window.addEventListener('beforeinstallprompt', (event) => {
    event.preventDefault();
    set(event as InstallPrompt);
  });
  window.addEventListener('appinstalled', () => {
    set(null);
  });
}

const subscribe = (listener: () => void) => {
  listeners.add(listener);
  return () => listeners.delete(listener);
};

/** The way to install the site, when this browser offers one. */
export function useInstall(): (() => Promise<void>) | null {
  const current = useSyncExternalStore(subscribe, () => offer);
  if (!current) return null;
  return async () => {
    await current.prompt();
    // The browser accepts one answer for each offer.
    set(null);
  };
}
